import os
import sqlite3

from dsa import ClaimRecord, ItemRecord


DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "campusfind.db")


def resolve_db_path(db_path=None):
    if db_path:
        return db_path
    return os.environ.get("CAMPUSFIND_DB_PATH", DEFAULT_DB_PATH)


def get_connection(db_path=None):
    conn = sqlite3.connect(resolve_db_path(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path=None):
    conn = get_connection(db_path)
    try:
        cur = conn.cursor()
        cur.execute(
            "CREATE TABLE IF NOT EXISTS items ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "name TEXT NOT NULL, "
            "category TEXT NOT NULL, "
            "description TEXT NOT NULL, "
            "location TEXT NOT NULL, "
            "date TEXT NOT NULL, "
            "type TEXT NOT NULL, "
            "status TEXT NOT NULL)"
        )
        cur.execute(
            "CREATE TABLE IF NOT EXISTS deleted_stack ("
            "stack_pos INTEGER PRIMARY KEY AUTOINCREMENT, "
            "item_id INTEGER NOT NULL, "
            "name TEXT NOT NULL, "
            "category TEXT NOT NULL, "
            "description TEXT NOT NULL, "
            "location TEXT NOT NULL, "
            "date TEXT NOT NULL, "
            "type TEXT NOT NULL, "
            "status TEXT NOT NULL)"
        )
        cur.execute(
            "CREATE TABLE IF NOT EXISTS claims ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "item_id INTEGER NOT NULL, "
            "claimant_name TEXT NOT NULL, "
            "contact TEXT NOT NULL, "
            "proof TEXT NOT NULL, "
            "status TEXT NOT NULL, "
            "created_at TEXT NOT NULL)"
        )
        conn.commit()
    finally:
        conn.close()


def count_items(db_path=None):
    conn = get_connection(db_path)
    try:
        row = conn.execute("SELECT COUNT(*) AS cnt FROM items").fetchone()
        return int(row["cnt"])
    finally:
        conn.close()


def count_deleted_stack(db_path=None):
    conn = get_connection(db_path)
    try:
        row = conn.execute("SELECT COUNT(*) AS cnt FROM deleted_stack").fetchone()
        return int(row["cnt"])
    finally:
        conn.close()


def insert_item(name, category, description, location, item_date, item_type, status, db_path=None):
    conn = get_connection(db_path)
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO items (name, category, description, location, date, type, status) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (name, category, description, location, item_date, item_type, status),
        )
        new_id = cur.lastrowid
        conn.commit()
        return ItemRecord(new_id, name, category, description, location, item_date, item_type, status)
    finally:
        conn.close()


def update_item_db(item_id, name, category, description, location, item_date, item_type, status, db_path=None):
    conn = get_connection(db_path)
    try:
        conn.execute(
            "UPDATE items SET name = ?, category = ?, description = ?, location = ?, date = ?, type = ?, status = ? "
            "WHERE id = ?",
            (name, category, description, location, item_date, item_type, status, int(item_id)),
        )
        conn.commit()
    finally:
        conn.close()


def update_item_status_db(item_id, status, db_path=None):
    conn = get_connection(db_path)
    try:
        conn.execute("UPDATE items SET status = ? WHERE id = ?", (status, int(item_id)))
        conn.commit()
    finally:
        conn.close()


def delete_item_to_stack_db(record, db_path=None):
    conn = get_connection(db_path)
    try:
        conn.execute("DELETE FROM items WHERE id = ?", (int(record.id),))
        conn.execute(
            "INSERT INTO deleted_stack (item_id, name, category, description, location, date, type, status) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                int(record.id),
                record.name,
                record.category,
                record.description,
                record.location,
                record.date,
                record.type,
                record.status,
            ),
        )
        conn.commit()
    finally:
        conn.close()


def pop_stack_to_item_db(db_path=None):
    conn = get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT stack_pos, item_id, name, category, description, location, date, type, status "
            "FROM deleted_stack ORDER BY stack_pos DESC LIMIT 1"
        ).fetchone()
        if row is None:
            return None
        conn.execute("DELETE FROM deleted_stack WHERE stack_pos = ?", (row["stack_pos"],))
        conn.execute(
            "INSERT INTO items (id, name, category, description, location, date, type, status) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                row["item_id"],
                row["name"],
                row["category"],
                row["description"],
                row["location"],
                row["date"],
                row["type"],
                row["status"],
            ),
        )
        conn.commit()
        return ItemRecord(
            row["item_id"],
            row["name"],
            row["category"],
            row["description"],
            row["location"],
            row["date"],
            row["type"],
            row["status"],
        )
    finally:
        conn.close()


def insert_claim(item_id, claimant_name, contact, proof, status, created_at, db_path=None):
    conn = get_connection(db_path)
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO claims (item_id, claimant_name, contact, proof, status, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (int(item_id), claimant_name, contact, proof, status, created_at),
        )
        new_id = cur.lastrowid
        conn.commit()
        return ClaimRecord(new_id, item_id, claimant_name, contact, proof, status, created_at)
    finally:
        conn.close()


def update_claim_status_db(claim_id, status, db_path=None):
    conn = get_connection(db_path)
    try:
        conn.execute("UPDATE claims SET status = ? WHERE id = ?", (status, int(claim_id)))
        conn.commit()
    finally:
        conn.close()


def fetch_all_claims(db_path=None):
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT id, item_id, claimant_name, contact, proof, status, created_at "
            "FROM claims ORDER BY id ASC"
        ).fetchall()
        claims = []
        for row in rows:
            claims.append(
                ClaimRecord(
                    row["id"],
                    row["item_id"],
                    row["claimant_name"],
                    row["contact"],
                    row["proof"],
                    row["status"],
                    row["created_at"],
                )
            )
        return claims
    finally:
        conn.close()


def load_engine_from_db(engine, db_path=None):
    engine.clear_all()
    conn = get_connection(db_path)
    try:
        item_rows = conn.execute(
            "SELECT id, name, category, description, location, date, type, status "
            "FROM items ORDER BY id ASC"
        ).fetchall()
        for row in item_rows:
            rec = ItemRecord(
                row["id"],
                row["name"],
                row["category"],
                row["description"],
                row["location"],
                row["date"],
                row["type"],
                row["status"],
            )
            engine.add_record(rec)
        stack_rows = conn.execute(
            "SELECT item_id, name, category, description, location, date, type, status "
            "FROM deleted_stack ORDER BY stack_pos ASC"
        ).fetchall()
        for row in stack_rows:
            rec = ItemRecord(
                row["item_id"],
                row["name"],
                row["category"],
                row["description"],
                row["location"],
                row["date"],
                row["type"],
                row["status"],
            )
            engine.undo_stack.push(rec)
        claim_rows = conn.execute(
            "SELECT id, item_id, claimant_name, contact, proof, status, created_at "
            "FROM claims WHERE status = 'pending' ORDER BY id ASC"
        ).fetchall()
        for row in claim_rows:
            claim = ClaimRecord(
                row["id"],
                row["item_id"],
                row["claimant_name"],
                row["contact"],
                row["proof"],
                row["status"],
                row["created_at"],
            )
            engine.enqueue_claim(claim)
    finally:
        conn.close()


def clear_all_tables(db_path=None):
    conn = get_connection(db_path)
    try:
        conn.execute("DELETE FROM claims")
        conn.execute("DELETE FROM deleted_stack")
        conn.execute("DELETE FROM items")
        conn.execute("DELETE FROM sqlite_sequence")
        conn.commit()
    finally:
        conn.close()

from datetime import datetime
import hmac
import os

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

from benchmark import run_all_benchmarks
from db import (
    delete_item_to_stack_db,
    fetch_all_claims,
    insert_claim,
    insert_item,
    load_engine_from_db,
    pop_stack_to_item_db,
    update_claim_status_db,
    update_item_db,
    update_item_status_db,
)
from dsa import CampusFindEngine, bubble_sort, insertion_sort
from seed import seed_database


app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or os.urandom(24)

engine = CampusFindEngine()


def bootstrap_application():
    seed_database(force=False)
    load_engine_from_db(engine)


bootstrap_application()


def get_reviewer_password():
    return os.environ.get("REVIEWER_PASSWORD", "")


def is_reviewer_authed():
    configured = get_reviewer_password()
    return bool(configured) and bool(session.get("reviewer_authed"))


def require_reviewer():
    if not is_reviewer_authed():
        abort(403)


class SortComparisonView:
    def __init__(self, field, direction, active_algo, bubble_res, insertion_res, count):
        self.field = field
        self.direction = direction
        self.active_algo = active_algo
        self.bubble_cmp = bubble_res.comparisons
        self.bubble_swaps = bubble_res.swaps
        self.bubble_ms = round(bubble_res.elapsed_ms, 4)
        self.insertion_cmp = insertion_res.comparisons
        self.insertion_shifts = insertion_res.swaps
        self.insertion_ms = round(insertion_res.elapsed_ms, 4)
        self.count = count


def count_stats(records):
    lost_count = 0
    found_count = 0
    returned_count = 0
    for rec in records:
        if rec.type == "lost":
            lost_count += 1
        elif rec.type == "found":
            found_count += 1
        if rec.status == "returned":
            returned_count += 1
    return len(records), lost_count, found_count, returned_count


@app.route("/")
def index():
    all_records = engine.records.to_list()
    total_cnt, lost_cnt, found_cnt, returned_cnt = count_stats(all_records)

    q = request.args.get("q", "").strip()
    search_field = request.args.get("search_field", "all")
    lookup_mode = request.args.get("lookup_mode", "")
    lookup_key = request.args.get("lookup_key", "").strip()
    type_filter = request.args.get("type_filter", "all")
    sort_by = request.args.get("sort_by", "none")
    sort_dir = request.args.get("sort_dir", "asc")
    algo = request.args.get("algo", "insertion")
    match_id_raw = request.args.get("match_id", "").strip()

    displayed = all_records
    search_meta = None
    lookup_meta = None

    if lookup_mode and lookup_key:
        if lookup_mode == "id":
            try:
                target_id = int(lookup_key)
                found_rec, cmp_cnt = engine.get_by_id(target_id)
                if found_rec is not None:
                    displayed = [found_rec]
                    lookup_meta = (
                        "Hash ID lookup for #"
                        + str(target_id)
                        + " found 1 record ("
                        + str(cmp_cnt)
                        + " hash probe comparison(s))."
                    )
                else:
                    displayed = []
                    lookup_meta = (
                        "Missing key: no record exists for ID #"
                        + str(target_id)
                        + " ("
                        + str(cmp_cnt)
                        + " comparison(s))."
                    )
            except ValueError:
                displayed = []
                lookup_meta = "Invalid ID key: please enter a numeric item ID."
        elif lookup_mode == "name":
            matched_recs, cmp_cnt = engine.get_by_normalized_name(lookup_key)
            displayed = matched_recs
            if matched_recs:
                lookup_meta = (
                    "Hash normalized-name lookup for '"
                    + lookup_key
                    + "' returned "
                    + str(len(matched_recs))
                    + " record(s) ("
                    + str(cmp_cnt)
                    + " bucket comparison(s))."
                )
            else:
                lookup_meta = (
                    "Missing key: no record matches normalized name '"
                    + lookup_key
                    + "' ("
                    + str(cmp_cnt)
                    + " comparison(s))."
                )
    elif q:
        search_res = engine.search_linear(q, field=search_field)
        displayed = search_res.items
        search_meta = (
            "Linear search for '"
            + q
            + "' ("
            + search_field
            + ") found "
            + str(len(displayed))
            + " match(es) in "
            + str(round(search_res.elapsed_ms, 4))
            + " ms ("
            + str(search_res.comparisons)
            + " comparisons)."
        )

    if type_filter in ("lost", "found"):
        filtered = []
        for rec in displayed:
            if rec.type == type_filter:
                filtered.append(rec)
        displayed = filtered

    sort_comparison = None
    if sort_by in ("name", "date"):
        reverse_flag = sort_dir == "desc"
        bubble_res = bubble_sort(displayed, field=sort_by, reverse=reverse_flag)
        insertion_res = insertion_sort(displayed, field=sort_by, reverse=reverse_flag)
        displayed = bubble_res.items if algo == "bubble" else insertion_res.items
        sort_comparison = SortComparisonView(
            sort_by,
            sort_dir,
            algo,
            bubble_res,
            insertion_res,
            len(displayed),
        )

    match_target = None
    match_suggestions = []
    match_meta = None
    if match_id_raw:
        try:
            m_id = int(match_id_raw)
            match_target, _ = engine.get_by_id(m_id)
            if match_target is not None and match_target.type == "lost":
                match_suggestions, m_cmp, m_ms = engine.get_matches_for_lost_item(m_id)
                match_meta = (
                    "Category hash index checked against '"
                    + match_target.category
                    + "' ("
                    + str(m_cmp)
                    + " comparison(s), "
                    + str(round(m_ms, 4))
                    + " ms)."
                )
            elif match_target is not None:
                flash("Match suggestions are generated for lost items.", "info")
                match_target = None
        except ValueError:
            match_target = None

    _, id_cap, _, id_collisions, _ = engine.id_index.bucket_stats()
    _, cat_cap, cat_non_empty, cat_collisions, _ = engine.category_index.bucket_stats()

    return render_template(
        "index.html",
        items=displayed,
        total_cnt=total_cnt,
        lost_cnt=lost_cnt,
        found_cnt=found_cnt,
        returned_cnt=returned_cnt,
        undo_count=engine.undo_stack.length(),
        undo_top=engine.undo_stack.peek(),
        queue_count=engine.claim_queue.length(),
        q=q,
        search_field=search_field,
        lookup_mode=lookup_mode,
        lookup_key=lookup_key,
        type_filter=type_filter,
        sort_by=sort_by,
        sort_dir=sort_dir,
        algo=algo,
        search_meta=search_meta,
        lookup_meta=lookup_meta,
        sort_comparison=sort_comparison,
        match_target=match_target,
        match_suggestions=match_suggestions,
        match_meta=match_meta,
        id_collisions=id_collisions,
        id_cap=id_cap,
        cat_non_empty=cat_non_empty,
        cat_cap=cat_cap,
        cat_collisions=cat_collisions,
        is_reviewer=is_reviewer_authed(),
    )


@app.route("/add", methods=["GET", "POST"])
def add_item():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        location = request.form.get("location", "").strip()
        item_date = request.form.get("date", "").strip()
        item_type = request.form.get("type", "lost").strip()
        status = request.form.get("status", "open").strip()

        if not name or not category or not location or not item_date:
            flash("Name, category, location, and date are required.", "error")
            return render_template("form.html", mode="add", item=None)

        if item_type not in ("lost", "found"):
            item_type = "lost"
        if status not in ("open", "claimed", "returned"):
            status = "open"

        rec = insert_item(name, category, description, location, item_date, item_type, status)
        engine.add_record(rec)
        flash("Added record #" + str(rec.id) + " (" + rec.name + ") to linked list and hash indexes.", "success")
        return redirect(url_for("index"))

    return render_template("form.html", mode="add", item=None)


@app.route("/edit/<int:item_id>", methods=["GET", "POST"])
def edit_item(item_id):
    require_reviewer()
    existing, _ = engine.get_by_id(item_id)
    if existing is None:
        flash("Record #" + str(item_id) + " was not found.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        location = request.form.get("location", "").strip()
        item_date = request.form.get("date", "").strip()
        item_type = request.form.get("type", existing.type).strip()
        status = request.form.get("status", existing.status).strip()

        if not name or not category or not location or not item_date:
            flash("Name, category, location, and date are required.", "error")
            return render_template("form.html", mode="edit", item=existing)

        if item_type not in ("lost", "found"):
            item_type = existing.type
        if status not in ("open", "claimed", "returned"):
            status = existing.status

        update_item_db(item_id, name, category, description, location, item_date, item_type, status)
        engine.update_record(item_id, name, category, description, location, item_date, item_type, status)
        flash("Updated record #" + str(item_id) + " and refreshed indexes.", "success")
        return redirect(url_for("index"))

    return render_template("form.html", mode="edit", item=existing)


@app.route("/delete/<int:item_id>", methods=["POST"])
def delete_item(item_id):
    require_reviewer()
    removed = engine.delete_record(item_id)
    if removed is None:
        flash("Record #" + str(item_id) + " not found.", "error")
        return redirect(url_for("index"))
    delete_item_to_stack_db(removed)
    flash(
        "Deleted #"
        + str(removed.id)
        + " ("
        + removed.name
        + ") and pushed it onto the Undo Stack.",
        "info",
    )
    return redirect(url_for("index"))


@app.route("/undo", methods=["POST"])
def undo_delete():
    require_reviewer()
    if engine.undo_stack.is_empty():
        flash("Undo stack is empty — no deleted records to restore.", "info")
        return redirect(url_for("index"))
    restored_db = pop_stack_to_item_db()
    restored_mem = engine.undo_delete()
    restored = restored_mem or restored_db
    if restored is None:
        flash("Undo stack is empty — no deleted records to restore.", "info")
        return redirect(url_for("index"))
    flash(
        "Restored #"
        + str(restored.id)
        + " ("
        + restored.name
        + ") from Undo Stack and rebuilt hash indexes.",
        "success",
    )
    return redirect(url_for("index"))


@app.route("/claims", methods=["GET"])
def claims_page():
    preselect_item_id = request.args.get("item_id", "").strip()
    all_records = engine.records.to_list()
    claimable_items = []
    for rec in all_records:
        if rec.type == "found" and rec.status != "returned":
            claimable_items.append(rec)

    pending_queue = engine.claim_queue.to_list()
    all_claims = fetch_all_claims()
    processed_claims = []
    for c in all_claims:
        if c.status != "pending":
            processed_claims.append(c)

    reviewer_password = get_reviewer_password()
    is_reviewer = bool(session.get("reviewer_authed")) and bool(reviewer_password)

    return render_template(
        "claims.html",
        claimable_items=claimable_items,
        preselect_item_id=preselect_item_id,
        pending_queue=pending_queue,
        next_claim=engine.claim_queue.peek(),
        processed_claims=processed_claims,
        is_reviewer=is_reviewer,
        reviewer_configured=bool(reviewer_password),
        engine=engine,
    )


@app.route("/claims/submit", methods=["POST"])
def submit_claim():
    item_id_raw = request.form.get("item_id", "").strip()
    claimant_name = request.form.get("claimant_name", "").strip()
    contact = request.form.get("contact", "").strip()
    proof = request.form.get("proof", "").strip()

    try:
        item_id = int(item_id_raw)
    except ValueError:
        flash("Please choose a valid found item.", "error")
        return redirect(url_for("claims_page"))

    target_item, _ = engine.get_by_id(item_id)
    if target_item is None:
        flash("Selected item does not exist.", "error")
        return redirect(url_for("claims_page"))

    if target_item.status == "returned":
        flash("That item has already been marked returned.", "error")
        return redirect(url_for("claims_page"))

    if not claimant_name or not contact or not proof:
        flash("Claimant name, contact info, and proof of ownership are required.", "error")
        return redirect(url_for("claims_page", item_id=item_id))

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    claim = insert_claim(item_id, claimant_name, contact, proof, "pending", created_at)
    engine.enqueue_claim(claim)
    flash(
        "Claim #"
        + str(claim.id)
        + " for '"
        + target_item.name
        + "' added to the FIFO review queue.",
        "success",
    )
    return redirect(url_for("claims_page"))


@app.route("/reviewer/login", methods=["POST"])
def reviewer_login():
    configured = get_reviewer_password()
    if not configured:
        flash("Reviewer access is disabled because REVIEWER_PASSWORD is not set.", "error")
        return redirect(url_for("claims_page"))

    entered = request.form.get("password", "")
    if hmac.compare_digest(entered, configured):
        session["reviewer_authed"] = True
        flash("Reviewer session unlocked.", "success")
    else:
        flash("Incorrect reviewer password.", "error")
    return redirect(url_for("claims_page"))


@app.route("/reviewer/logout", methods=["POST"])
def reviewer_logout():
    session.pop("reviewer_authed", None)
    flash("Logged out of reviewer panel.", "info")
    return redirect(url_for("claims_page"))


@app.route("/claims/review", methods=["POST"])
def review_claim():
    configured = get_reviewer_password()
    if not configured or not session.get("reviewer_authed"):
        flash("Reviewer authentication required.", "error")
        return redirect(url_for("claims_page"))

    decision = request.form.get("decision", "").strip()
    if decision not in ("approve", "reject"):
        flash("Invalid review action.", "error")
        return redirect(url_for("claims_page"))

    if engine.claim_queue.is_empty():
        flash("Claims queue is empty — nothing to review.", "info")
        return redirect(url_for("claims_page"))

    claim, item = engine.process_next_claim(decision)
    if claim is None:
        flash("Claims queue is empty.", "info")
        return redirect(url_for("claims_page"))

    update_claim_status_db(claim.id, claim.status)
    if decision == "approve" and item is not None:
        update_item_status_db(item.id, "returned")
        flash(
            "Approved claim #"
            + str(claim.id)
            + " (FIFO front). Item #"
            + str(item.id)
            + " ("
            + item.name
            + ") marked returned.",
            "success",
        )
    else:
        flash("Rejected claim #" + str(claim.id) + " (FIFO front).", "info")
    return redirect(url_for("claims_page"))


@app.route("/performance")
def performance_page():
    rows = run_all_benchmarks([50, 100, 500])
    id_stats = engine.id_index.bucket_stats()
    name_stats = engine.name_index.bucket_stats()
    cat_stats = engine.category_index.bucket_stats()
    return render_template(
        "performance.html",
        rows=rows,
        id_stats=id_stats,
        name_stats=name_stats,
        cat_stats=cat_stats,
        record_count=engine.records.length(),
        stack_count=engine.undo_stack.length(),
        queue_count=engine.claim_queue.length(),
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)

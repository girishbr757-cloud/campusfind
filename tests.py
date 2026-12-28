import os
import tempfile
import unittest

os.environ["REVIEWER_PASSWORD"] = "test-reviewer-secret"

import app as app_module
import db
from dsa import CampusFindEngine, HashTable, ItemRecord, bubble_sort, insertion_sort
import seed


class CampusFindTestSuite(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.tmp_dir, "test_campusfind.db")
        os.environ["CAMPUSFIND_DB_PATH"] = self.db_path
        seed.seed_database(db_path=self.db_path, force=True)
        db.load_engine_from_db(app_module.engine, db_path=self.db_path)
        self.client = app_module.app.test_client()

    def test_seed_count_and_duplicate_names(self):
        self.assertGreaterEqual(app_module.engine.records.length(), 50)
        dups, _ = app_module.engine.get_by_normalized_name("  graphing   calculator fx-991ex ")
        self.assertEqual(len(dups), 3)
        missing, _ = app_module.engine.get_by_normalized_name("unknown phantom item")
        self.assertEqual(missing, [])

    def test_hash_collisions_and_missing_keys(self):
        table = HashTable(53)
        table.put("Aa", 11)
        table.put("BB", 22)
        self.assertGreaterEqual(table.collision_count(), 1)
        self.assertEqual(table.get("Aa")[0], 11)
        self.assertEqual(table.get("BB")[0], 22)
        self.assertIsNone(table.get("missing")[0])
        self.assertTrue(table.delete("Aa")[0])
        self.assertIsNone(table.get("Aa")[0])

    def test_linear_search_hit_and_miss(self):
        hit = app_module.engine.search_linear("Calculator", field="name")
        self.assertGreaterEqual(len(hit.items), 3)
        miss = app_module.engine.search_linear("zzzznonexistent", field="all")
        self.assertEqual(len(miss.items), 0)

    def test_bubble_and_insertion_sort_parity(self):
        items = app_module.engine.records.to_list()
        b_name = bubble_sort(items, field="name")
        i_name = insertion_sort(items, field="name")
        self.assertEqual([x.id for x in b_name.items], [x.id for x in i_name.items])
        b_date = bubble_sort(items, field="date", reverse=True)
        i_date = insertion_sort(items, field="date", reverse=True)
        self.assertEqual([x.id for x in b_date.items], [x.id for x in i_date.items])

    def test_match_suggestions_and_nomatch(self):
        matches, _, _ = app_module.engine.get_matches_for_lost_item(1)
        self.assertGreaterEqual(len(matches), 1)
        self.assertEqual(matches[0].item.id, 2)
        empty_cat_matches, _, _ = app_module.engine.get_matches_for_lost_item(38)
        self.assertEqual(empty_cat_matches, [])
        unrelated_matches, _, _ = app_module.engine.get_matches_for_lost_item(37)
        self.assertEqual(unrelated_matches, [])

    def test_empty_stack_queue_and_undo_lifo(self):
        fresh = CampusFindEngine()
        self.assertIsNone(fresh.undo_delete())
        self.assertIsNone(fresh.process_next_claim("approve")[0])
        d1 = app_module.engine.delete_record(1)
        d2 = app_module.engine.delete_record(4)
        self.assertEqual(d1.id, 1)
        self.assertEqual(d2.id, 4)
        self.assertIsNone(app_module.engine.get_by_id(4)[0])
        r2 = app_module.engine.undo_delete()
        r1 = app_module.engine.undo_delete()
        self.assertEqual(r2.id, 4)
        self.assertEqual(r1.id, 1)
        self.assertIsNotNone(app_module.engine.get_by_id(4)[0])

    def test_claims_fifo_and_reviewer_auth(self):
        res_unauth = self.client.post("/claims/review", data={"decision": "approve"}, follow_redirects=True)
        self.assertIn(b"Reviewer authentication required", res_unauth.data)
        self.client.post("/reviewer/login", data={"password": "test-reviewer-secret"})
        res_rej = self.client.post("/claims/review", data={"decision": "reject"}, follow_redirects=True)
        self.assertIn(b"Rejected claim", res_rej.data)
        res_app = self.client.post("/claims/review", data={"decision": "approve"}, follow_redirects=True)
        self.assertIn(b"marked returned", res_app.data)
        item2, _ = app_module.engine.get_by_id(2)
        self.assertEqual(item2.status, "returned")

    def test_reviewer_only_edit_delete_undo(self):
        page = self.client.get("/")
        self.assertNotIn(b">Delete<", page.data)
        self.assertNotIn(b"Undo Last Delete", page.data)
        self.assertEqual(self.client.get("/edit/1").status_code, 403)
        self.assertEqual(self.client.post("/edit/1", data={"name": "Hack"}).status_code, 403)
        self.assertEqual(self.client.post("/delete/1").status_code, 403)
        self.assertEqual(self.client.post("/undo").status_code, 403)
        self.assertIsNotNone(app_module.engine.get_by_id(1)[0])

        self.client.post("/reviewer/login", data={"password": "test-reviewer-secret"})
        authed_page = self.client.get("/")
        self.assertIn(b">Delete<", authed_page.data)
        res_del = self.client.post("/delete/1", follow_redirects=True)
        self.assertEqual(res_del.status_code, 200)
        self.assertIsNone(app_module.engine.get_by_id(1)[0])
        res_undo = self.client.post("/undo", follow_redirects=True)
        self.assertEqual(res_undo.status_code, 200)
        self.assertIsNotNone(app_module.engine.get_by_id(1)[0])

    def test_routes_http_200(self):
        for route in ("/", "/add", "/claims", "/performance", "/?match_id=1", "/?sort_by=date&algo=bubble"):
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 200)


if __name__ == "__main__":
    unittest.main()

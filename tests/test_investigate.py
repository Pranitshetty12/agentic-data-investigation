import os
import sqlite3
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from investigate.guard import QueryRefused, run
from investigate.report import investigate

BEFORE, AFTER = ("2026-01-01", "2026-01-04"), ("2026-01-04", "2026-01-07")


class InvestigateTest(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:", isolation_level=None)
        self.conn.execute("CREATE TABLE orders(order_id, day, segment, amount)")
        n = 0
        for day in range(1, 7):
            for segment in ("north", "south"):
                amount = 40 if segment == "south" and day >= 4 else 100
                self.conn.execute("INSERT INTO orders VALUES (?, ?, ?, ?)", (n, f"2026-01-0{day}", segment, amount))
                n += 1

    def tearDown(self):
        self.conn.close()

    def test_writes_are_refused(self):
        for sql in ("DELETE FROM orders", "DROP TABLE orders", "UPDATE orders SET amount = 0", "PRAGMA user_version = 1",
                    "ATTACH 'x.db' AS x", "SELECT 1; DELETE FROM orders"):
            with self.assertRaises(QueryRefused, msg=sql):
                run(self.conn, sql)
        self.assertEqual(run(self.conn, "SELECT count(*) FROM orders"), [(12,)])

    def test_limits(self):
        with self.assertRaises(QueryRefused):
            run(self.conn, "SELECT * FROM orders", max_rows=5)
        with self.assertRaises(QueryRefused):
            run(self.conn, "SELECT count(*) FROM " + ", ".join(f"orders o{i}" for i in range(9)), max_seconds=0.05)

    def test_finds_the_changed_segment(self):
        report = investigate(self.conn, BEFORE, AFTER)
        self.assertEqual(report["total_change"], -180)
        self.assertEqual(report["segment_changes"][0], ("south", -180))
        self.assertFalse(report["needs_review"])

    def test_data_issues_block_a_conclusion(self):
        self.conn.execute("INSERT INTO orders SELECT * FROM orders WHERE order_id = 11")
        self.conn.execute("DELETE FROM orders WHERE day = '2026-01-05'")
        report = investigate(self.conn, BEFORE, AFTER)
        self.assertTrue(report["needs_review"])
        self.assertEqual(report["data_issues"], ["after: 1 duplicates", "after: 1 missing_days"])
        self.assertIn("no segment", report["unverified"][0])


if __name__ == "__main__":
    unittest.main()

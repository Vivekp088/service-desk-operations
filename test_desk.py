import unittest, tempfile, sqlite3
from desk import apply, queue, make, connect


class Desk(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        self.runop("join", "A", "support")

    def runop(self, *args, now=100):
        apply(self.db, *args, now=now)

    def test_leave(self):
        self.runop("register", "PC")
        self.runop("assign", "PC", "A")
        self.runop("leave", "A")
        self.assertIsNone(self.db.execute("select owner from assets").fetchone()[0])
        with self.assertRaises(ValueError):
            self.runop("assign", "PC", "A")

    def test_assignment(self):
        self.runop("register", "PC")
        self.runop("assign", "PC", "A")
        with self.assertRaises(ValueError):
            self.runop("assign", "PC", "A")
        self.runop("return", "PC")
        self.runop("move", "A", "analyst")

    def test_sla(self):
        self.runop("urgent", "A", "VPN")
        self.assertEqual(queue(self.db, 3701)[0]["sla"], "Overdue")
        with self.assertRaises(ValueError):
            self.runop("leave", "A")
        self.runop("resolve", "1", "reset", now=3700)
        self.assertEqual(queue(self.db, 9000)[0]["sla"], "Met")
        self.runop("leave", "A")

    def test_duplicate(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.runop("join", "A", "analyst")
        self.assertEqual(
            self.db.execute("select count(*) from events").fetchone()[0], 1
        )

    def test_ui(self):
        with tempfile.TemporaryDirectory() as tmp:
            c = make(tmp + "/x").test_client()
            self.assertEqual(c.post("/").status_code, 403)
            self.assertEqual(c.get("/").status_code, 200)
            with c.session_transaction() as s:
                token = s["token"]
            self.assertIn(
                b"&lt;pc&gt;",
                c.post(
                    "/",
                    data=dict(action="register", key="<pc>", token=token),
                    follow_redirects=True,
                ).data,
            )

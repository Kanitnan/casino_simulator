import unittest

from casino import database as db
from casino import game


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.conn = db.connect(":memory:")  # temporary in-memory DB

    def tearDown(self):
        self.conn.close()

    def test_TC21_register_and_login_ok(self):
        pid = db.create_player(self.conn, "alice", "pass1234")
        self.assertEqual(db.login(self.conn, "alice", "pass1234"), pid)
        self.assertEqual(db.get_credit(self.conn, pid), db.START_CREDIT)

    def test_TC22_wrong_password_rejected(self):
        db.create_player(self.conn, "alice", "pass1234")
        self.assertIsNone(db.login(self.conn, "alice", "wrong"))

    def test_TC23_unknown_user_rejected(self):
        self.assertIsNone(db.login(self.conn, "ghost", "whatever"))

    def test_TC24_duplicate_username_rejected(self):
        db.create_player(self.conn, "alice", "pass1234")
        with self.assertRaises(ValueError):
            db.create_player(self.conn, "alice", "other999")

    def test_TC25_empty_username_or_short_password_rejected(self):
        with self.assertRaises(ValueError):
            db.create_player(self.conn, "   ", "pass1234")
        with self.assertRaises(ValueError):
            db.create_player(self.conn, "bob", "123")

    def test_TC26_password_not_stored_in_plain_text(self):
        db.create_player(self.conn, "alice", "pass1234")
        row = self.conn.execute("SELECT password_hash, salt FROM Players").fetchone()
        self.assertNotIn("pass1234", row["password_hash"])
        self.assertNotEqual(row["password_hash"], "pass1234")

    def test_TC27_record_round_updates_credit_and_history(self):
        pid = db.create_player(self.conn, "alice", "pass1234")
        result = game.RoundResult(("1", "2", "3"), game.LOSE, 100, 0, 900)
        db.record_round(self.conn, pid, result)
        self.assertEqual(db.get_credit(self.conn, pid), 900)
        history = db.get_history(self.conn, pid)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["reels"], "123")

    def test_TC28_stats_sum_correctly(self):
        pid = db.create_player(self.conn, "alice", "pass1234")
        db.record_round(self.conn, pid, game.RoundResult(("1", "2", "3"), game.LOSE, 100, 0, 900))
        db.record_round(self.conn, pid, game.RoundResult(("7", "7", "7"), game.JACKPOT, 10, 3000, 3890))
        s = db.get_stats(self.conn, pid)
        self.assertEqual(s["rounds"], 2)
        self.assertEqual(s["total_bet"], 110)
        self.assertEqual(s["total_payout"], 3000)
        self.assertEqual(s["net"], 2890)
        self.assertEqual(s["jackpots"], 1)

    def test_TC29_reset_credit(self):
        pid = db.create_player(self.conn, "alice", "pass1234")
        db.record_round(self.conn, pid, game.RoundResult(("1", "2", "3"), game.LOSE, 990, 0, 10))
        db.reset_credit(self.conn, pid)
        self.assertEqual(db.get_credit(self.conn, pid), db.START_CREDIT)

    def test_TC30_players_do_not_see_each_others_history(self):
        a = db.create_player(self.conn, "alice", "pass1234")
        b = db.create_player(self.conn, "bob", "pass5678")
        db.record_round(self.conn, a, game.RoundResult(("1", "2", "3"), game.LOSE, 10, 0, 990))
        self.assertEqual(len(db.get_history(self.conn, b)), 0)


if __name__ == "__main__":
    unittest.main()
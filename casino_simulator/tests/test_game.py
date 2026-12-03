import random
import unittest

from casino import game


class FakeRng:
    """Fake rng that returns digits in a fixed order so test results are deterministic."""
    def __init__(self, seq):
        self.seq = list(seq)

    def choice(self, _):
        return self.seq.pop(0)


class TestEvaluate(unittest.TestCase):
    def test_TC01_jackpot_777(self):
        self.assertEqual(game.evaluate(("7", "7", "7")), game.JACKPOT)

    def test_TC02_triple_other_digits(self):
        self.assertEqual(game.evaluate(("3", "3", "3")), game.TRIPLE)
        self.assertEqual(game.evaluate(("0", "0", "0")), game.TRIPLE)

    def test_TC03_two_match_is_lose(self):
        self.assertEqual(game.evaluate(("7", "7", "3")), game.LOSE)

    def test_TC04_all_different_is_lose(self):
        self.assertEqual(game.evaluate(("1", "2", "3")), game.LOSE)


class TestPayout(unittest.TestCase):
    def test_TC05_payout_jackpot(self):
        self.assertEqual(game.calc_payout(game.JACKPOT, 100), 30000)

    def test_TC06_payout_triple(self):
        self.assertEqual(game.calc_payout(game.TRIPLE, 100), 6000)

    def test_TC07_payout_lose(self):
        self.assertEqual(game.calc_payout(game.LOSE, 100), 0)


class TestValidateBet(unittest.TestCase):
    def test_TC08_bet_zero_rejected(self):
        with self.assertRaises(ValueError):
            game.validate_bet(0, 1000)

    def test_TC09_negative_bet_rejected(self):
        with self.assertRaises(ValueError):
            game.validate_bet(-50, 1000)

    def test_TC10_bet_exceeds_credit_rejected(self):
        with self.assertRaises(ValueError):
            game.validate_bet(2000, 1000)

    def test_TC11_below_minimum_rejected(self):
        with self.assertRaises(ValueError):
            game.validate_bet(game.MIN_BET - 1, 1000)

    def test_TC12_non_integer_rejected(self):
        for bad in (10.5, "100", None, True):
            with self.assertRaises(ValueError):
                game.validate_bet(bad, 1000)

    def test_TC13_bet_equal_to_credit_ok(self):
        game.validate_bet(1000, 1000)  # must not raise


class TestPlayRound(unittest.TestCase):
    def test_TC14_play_round_jackpot(self):
        r = game.play_round(1000, 100, FakeRng("777"))
        self.assertEqual(r.outcome, game.JACKPOT)
        self.assertEqual(r.credit_after, 1000 - 100 + 30000)

    def test_TC15_play_round_lose_deducts_bet(self):
        r = game.play_round(1000, 100, FakeRng("123"))
        self.assertEqual(r.outcome, game.LOSE)
        self.assertEqual(r.credit_after, 900)

    def test_TC16_play_round_triple(self):
        r = game.play_round(500, 10, FakeRng("555"))
        self.assertEqual(r.credit_after, 500 - 10 + 600)


class TestSimulationAndProbability(unittest.TestCase):
    def test_TC17_theoretical_rtp(self):
        self.assertAlmostEqual(game.theoretical_rtp(), 0.84, places=6)

    def test_TC18_simulation_close_to_theory(self):
        s = game.simulate(100_000, 10, random.Random(42))
        self.assertAlmostEqual(s["rtp"], 0.84, delta=0.15)
        self.assertLess(s["net"], 0)  # the house has the edge

    def test_TC19_simulation_invalid_rounds(self):
        with self.assertRaises(ValueError):
            game.simulate(0)

    def test_TC20_spin_returns_three_digits(self):
        reels = game.spin(random.Random(1))
        self.assertEqual(len(reels), 3)
        self.assertTrue(all(d in game.DIGITS for d in reels))


if __name__ == "__main__":
    unittest.main()
"""
game.py - Game logic (no database or screen code here)

Rules: spin 3 reels, each showing a digit 0-9
  - 7 7 7                    -> JACKPOT  pays x300
  - any other triple match   -> TRIPLE   pays x60
  - anything else            -> LOSE     pays x0

Probabilities: JACKPOT = 1/1000, TRIPLE = 9/1000
Theoretical RTP = 0.001*300 + 0.009*60 = 0.84  (house edge 16%)
"""
import random
from dataclasses import dataclass

DIGITS = "0123456789"
REEL_COUNT = 3
JACKPOT_REELS = ("7", "7", "7")

JACKPOT_MULTIPLIER = 300
TRIPLE_MULTIPLIER = 60
MIN_BET = 10

JACKPOT = "JACKPOT"
TRIPLE = "TRIPLE"
LOSE = "LOSE"


@dataclass(frozen=True)
class RoundResult:
    reels: tuple
    outcome: str
    bet: int
    payout: int
    credit_after: int


def spin(rng=None):
    """Spin 3 reels. Returns a tuple of digit characters, e.g. ('7','7','3')."""
    rng = rng or random
    return tuple(rng.choice(DIGITS) for _ in range(REEL_COUNT))


def evaluate(reels):
    """Decide the outcome from the 3 reels."""
    reels = tuple(reels)
    if reels == JACKPOT_REELS:
        return JACKPOT
    if reels[0] == reels[1] == reels[2]:
        return TRIPLE
    return LOSE


def calc_payout(outcome, bet):
    """Total prize (stake included) for the given outcome."""
    if outcome == JACKPOT:
        return bet * JACKPOT_MULTIPLIER
    if outcome == TRIPLE:
        return bet * TRIPLE_MULTIPLIER
    return 0


def validate_bet(bet, credit):
    """Validate a bet. Raises ValueError with a message if it is invalid."""
    if isinstance(bet, bool) or not isinstance(bet, int):
        raise ValueError("The bet must be a whole number")
    if bet < MIN_BET:
        raise ValueError(f"Minimum bet is {MIN_BET} credits")
    if bet > credit:
        raise ValueError("Not enough credit")


def play_round(credit, bet, rng=None):
    """Play one round: deduct the bet, spin, evaluate, pay out."""
    validate_bet(bet, credit)
    reels = spin(rng)
    outcome = evaluate(reels)
    payout = calc_payout(outcome, bet)
    return RoundResult(reels, outcome, bet, payout, credit - bet + payout)


def theoretical_rtp():
    """Expected Return To Player according to the probabilities."""
    total = len(DIGITS) ** REEL_COUNT
    p_jackpot = 1 / total
    p_triple = (len(DIGITS) - 1) / total
    return p_jackpot * JACKPOT_MULTIPLIER + p_triple * TRIPLE_MULTIPLIER


def simulate(rounds, bet=MIN_BET, rng=None):
    """Simulate many rounds (unlimited credit) to see long-run statistics."""
    if rounds <= 0:
        raise ValueError("Number of rounds must be greater than 0")
    validate_bet(bet, bet)
    jackpots = triples = total_payout = 0
    for _ in range(rounds):
        outcome = evaluate(spin(rng))
        total_payout += calc_payout(outcome, bet)
        if outcome == JACKPOT:
            jackpots += 1
        elif outcome == TRIPLE:
            triples += 1
    total_bet = rounds * bet
    return {
        "rounds": rounds,
        "bet": bet,
        "total_bet": total_bet,
        "total_payout": total_payout,
        "net": total_payout - total_bet,
        "rtp": total_payout / total_bet,
        "jackpots": jackpots,
        "triples": triples,
    }
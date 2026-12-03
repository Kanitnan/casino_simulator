"""
simulate.py - โหมดจำลองการเล่นหลายพันตา เพื่อแสดงผลของ House Edge

ผู้เล่นในการจำลองใช้กลยุทธ์ง่าย ๆ คือ แทงเท่าเดิมทุกตา:
  slot -> หมุนสล็อต | hilo -> แทง "สูง" | roulette -> แทง "สีแดง"
เล่นจนครบจำนวนตา หรือจนเครดิตไม่พอเดิมพัน (หมดตัว)
"""
import random

import games

SIM_GAMES = ("slot", "hilo", "roulette")


def _one_round(game, bet, rng):
    if game == "slot":
        return games.play_slot(bet, rng)[1]
    if game == "hilo":
        return games.play_hilo(bet, "high", rng)[1]
    return games.play_roulette(bet, "color", "red", rng)[2]


def _check(game, rounds, bet):
    if game not in SIM_GAMES:
        raise ValueError("ไม่รู้จักเกมนี้")
    if rounds <= 0 or bet <= 0:
        raise ValueError("จำนวนตาและเงินเดิมพันต้องมากกว่า 0")


def simulate_session(game, rounds, bet, start_credit, seed=None):
    """จำลองผู้เล่น 1 คน คืน dict สรุปผล"""
    _check(game, rounds, bet)
    rng = random.Random(seed)
    credit = start_credit
    played = wins = total_bet = total_payout = 0

    for _ in range(rounds):
        if credit < bet:          # เครดิตไม่พอ = หมดตัว
            break
        payout = _one_round(game, bet, rng)
        credit += payout - bet
        played += 1
        total_bet += bet
        total_payout += payout
        if payout > 0:
            wins += 1

    return {
        "rounds_played": played,
        "wins": wins,
        "win_rate": wins / played if played else 0.0,
        "total_bet": total_bet,
        "total_payout": total_payout,
        "net": credit - start_credit,
        "final_credit": credit,
        "rtp": total_payout / total_bet if total_bet else 0.0,
    }


def simulate_many_players(game, players, rounds, bet, start_credit, seed=None):
    """จำลองผู้เล่นหลายคน แล้วหาค่าเฉลี่ย (เห็นภาพ House Edge ชัดขึ้น)"""
    _check(game, rounds, bet)
    if players <= 0:
        raise ValueError("จำนวนผู้เล่นต้องมากกว่า 0")
    master = random.Random(seed)
    total_final = 0
    profit_count = 0
    broke_count = 0
    for _ in range(players):
        r = simulate_session(game, rounds, bet, start_credit,
                             seed=master.randint(0, 10**9))
        total_final += r["final_credit"]
        if r["final_credit"] > start_credit:
            profit_count += 1
        if r["final_credit"] < bet:
            broke_count += 1
    avg_final = total_final / players
    return {
        "players": players,
        "avg_final_credit": avg_final,
        "avg_net": avg_final - start_credit,
        "pct_profit": 100 * profit_count / players,
        "pct_broke": 100 * broke_count / players,
    }
from casino import database as db
from casino import game

BANNER = """
==========================================
   CASINO SIMULATOR  (virtual credits only)
   A game for learning about probability
==========================================
"""


def ask_int(prompt):
    """Read a whole number; keep asking until valid (so typos never crash the program)."""
    while True:
        text = input(prompt).strip()
        try:
            return int(text)
        except ValueError:
            print("  ! Please enter a whole number")


def show_rules():
    print(f"""
Rules: 3 reels, each shows a digit 0-9 (minimum bet {game.MIN_BET})
  7 7 7        = JACKPOT  pays x{game.JACKPOT_MULTIPLIER}
  Any triple   = TRIPLE   pays x{game.TRIPLE_MULTIPLIER}  (e.g. 333, 999)
  Otherwise    = lose
Theoretical RTP = {game.theoretical_rtp():.0%}  (in the long run you lose about {1 - game.theoretical_rtp():.0%} of every bet)
""")


def do_register(conn):
    username = input("New username: ")
    password = input("Password (at least 4 characters): ")
    try:
        db.create_player(conn, username, password)
        print("Registration successful! Please log in.")
    except ValueError as e:
        print(f"  ! {e}")


def do_login(conn):
    username = input("Username: ")
    password = input("Password: ")
    player_id = db.login(conn, username, password)
    if player_id is None:
        print("  ! Incorrect username or password")
    return player_id


def do_play(conn, player_id):
    while True:
        credit = db.get_credit(conn, player_id)
        if credit < game.MIN_BET:
            print("Not enough credit to keep playing (use 'Reset credit' in the player menu).")
            return
        bet = ask_int(f"Credit {credit} | Bet amount (0 = back to menu): ")
        if bet == 0:
            return
        try:
            result = game.play_round(credit, bet)
        except ValueError as e:
            print(f"  ! {e}")
            continue
        db.record_round(conn, player_id, result)
        print(f"  [ {' '.join(result.reels)} ]  ->  {result.outcome}")
        if result.payout:
            print(f"  You won {result.payout} credits")
        print(f"  Remaining credit: {result.credit_after}")


def do_simulate():
    rounds = ask_int("Number of rounds to simulate (e.g. 10000): ")
    bet = ask_int(f"Bet per round (minimum {game.MIN_BET}): ")
    try:
        s = game.simulate(rounds, bet)
    except ValueError as e:
        print(f"  ! {e}")
        return
    print(f"""
--- Simulation result: {s['rounds']:,} rounds ---
  Total bet      : {s['total_bet']:,}
  Total payout   : {s['total_payout']:,}
  Profit / loss  : {s['net']:+,}
  Actual RTP     : {s['rtp']:.1%}   (theory {game.theoretical_rtp():.1%})
  JACKPOT        : {s['jackpots']} times
  TRIPLE         : {s['triples']} times
  Conclusion: the longer you play, the closer the result gets to the theoretical value = the house always has the edge.""")


def do_history(conn, player_id):
    rows = db.get_history(conn, player_id)
    if not rows:
        print("No play history yet")
        return
    print("Last 10 rounds:")
    for r in rows:
        print(f"  #{r['round_id']:>4} | {' '.join(r['reels'])} | {r['outcome']:<7} "
              f"| bet {r['bet']:>5} | won {r['payout']:>6} | left {r['credit_after']}")
    s = db.get_stats(conn, player_id)
    print(f"Overall: {s['rounds']} rounds | total bet {s['total_bet']} "
          f"| total payout {s['total_payout']} | net {s['net']:+}")


def player_menu(conn, player_id):
    while True:
        print(f"\n--- Player menu (credit {db.get_credit(conn, player_id)}) ---")
        print("1) Play  2) Simulate many rounds  3) History/Stats  4) Rules  5) Reset credit  0) Log out")
        choice = input("Choose: ").strip()
        if choice == "1":
            do_play(conn, player_id)
        elif choice == "2":
            do_simulate()
        elif choice == "3":
            do_history(conn, player_id)
        elif choice == "4":
            show_rules()
        elif choice == "5":
            db.reset_credit(conn, player_id)
            print(f"Credit reset to {db.START_CREDIT}")
        elif choice == "0":
            return
        else:
            print("  ! Please choose 0-5 only")


def main():
    conn = db.connect()
    print(BANNER)
    show_rules()
    while True:
        print("\n1) Log in  2) Register  0) Quit")
        choice = input("Choose: ").strip()
        if choice == "1":
            player_id = do_login(conn)
            if player_id is not None:
                player_menu(conn, player_id)
        elif choice == "2":
            do_register(conn)
        elif choice == "0":
            print("Thanks for playing.")
            break
        else:
            print("  ! Please choose 0-2 only")
    conn.close()


if __name__ == "__main__":
    main()
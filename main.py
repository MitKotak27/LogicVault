"""LogicVault - a text-based escape game.  Usage: python main.py"""
import time

import leaderboard
import rooms
from player import Player
from rooms import QuitGame

MENU = """
===== LOGICVAULT =====
1. Start game
2. View leaderboard
3. Exit"""

RULES = """
You are locked inside LogicVault. Solve four puzzles to open the four doors.
Each wrong or invalid answer adds a 10-second penalty. Type 'quit' at any time to leave (no score saved).
The timer has started!"""


def ask_name():
    while True:
        print("Enter your name:")
        name = rooms.ask()
        if not name:
            print("Name cannot be empty.")
        elif len(name) > 20:
            print("Please use 20 characters or fewer.")
        else:
            return name


def play_game(clue_path, board_path, clock):
    try:
        player = Player(ask_name(), clock)
        print(RULES)
        player.start_timer()
        rooms.room_prime(player)
        rooms.room_fibonacci(player)
        rooms.room_triangle(player)
        rooms.room_secret_file(player, clue_path)
    except QuitGame:
        print("\nYou left the vault. No score saved.")
        return

    escape = player.finish()
    print("\nYou escaped!")
    print(f"Time: {player.time_taken} s Penalty: {player.penalties} s Escape time: {escape} s")
    try:
        rank = leaderboard.rank_for(leaderboard.load_scores(board_path), escape)
        leaderboard.save_score(board_path, player)
        print(f"You are #{rank} on the leaderboard!" if rank <= 5
              else "Not in the top 5 this time - try again!")
    except OSError as err:
        print(f"Could not save your score: {err}")


def main(clue_path="clues.txt", board_path="leaderboard.csv", clock=time.perf_counter):
    while True:
        print(MENU)
        try:
            choice = input(">> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if choice == "1":
            play_game(clue_path, board_path, clock)
        elif choice == "2":
            print(leaderboard.board_text(leaderboard.load_scores(board_path)))
        elif choice == "3":
            print("Thanks for playing LogicVault. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2 or 3.")


if __name__ == "__main__":
    main()

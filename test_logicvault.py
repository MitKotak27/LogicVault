"""Tests: python test_logicvault.py"""
import os
import random
import re
import tempfile
from datetime import datetime

import leaderboard
import rooms
from autoplay import autoplay
from player import Player

rows = []


def check(name, condition):
    rows.append((name, "PASS" if condition else "FAIL"))
    assert condition, name


def brute_next_prime(n):
    c = n + 1
    while c < 2 or any(c % i == 0 for i in range(2, c)):
        c += 1
    return c


# ---- Room 1 ----
check("next_prime matches brute force for 0..500", all(rooms.next_prime(n) == brute_next_prime(n) for n in range(0, 501)))
check("next_prime(23) = 29, next_prime(28) = 29", rooms.next_prime(23) == 29 and rooms.next_prime(28) == 29)

# ---- Room 2 ----
check("fib(1..8) = 1,1,2,3,5,8,13,21", [rooms.fib(i) for i in range(1, 9)] == [1, 1, 2, 3, 5, 8, 13, 21])
ok = True
for _ in range(500):
    shown, ans = rooms.make_fibonacci_puzzle()
    ok &= len(shown) == 6 and ans == shown[-1] + shown[-2] and all(shown[i] == shown[i-1] + shown[i-2] for i in range(2, 6))
check("500 Fibonacci puzzles: each term is the sum of the previous two", ok)

# ---- Room 3 ----
ok = True
for _ in range(2000):
    options, letter = rooms.make_triangle_puzzle()
    right = [o for o in options if rooms.is_right_angled(o)]
    ok &= len(options) == 3 and len(set(options)) == 3 and len(right) == 1 and options["ABC".index(letter)] == right[0]
check("2000 triangle puzzles: 3 distinct options, exactly one right-angled, letter correct", ok)
check("(6, 8, 10) is right-angled, (2, 3, 4) and (5, 5, 5) are not",
      rooms.is_right_angled((6, 8, 10)) and not rooms.is_right_angled((2, 3, 4)) and not rooms.is_right_angled((5, 5, 5)))

# ---- Room 4 ----
check("every line in clues.txt has exactly one word appearing 3 times",
      len(rooms.load_clue_lines("clues.txt")) == sum(1 for l in open("clues.txt") if l.strip()))
ok = True
for _ in range(500):
    words, ans, fb = rooms.make_secret_puzzle("clues.txt")
    ok &= rooms.words_appearing(rooms.count_words(" ".join(words))) == [ans] and not fb
check("500 secret puzzles: exactly one word appears 3 times and it is the answer", ok)
words, ans, fb = rooms.make_secret_puzzle("no_such_file.txt")
check("missing clue file -> built-in clues used", fb and ans in words)
check("sample 'key door key lamp door key' -> key", rooms.words_appearing(rooms.count_words("key door key lamp door key")) == ["key"])
random.seed(1)
orders = {" ".join(rooms.make_secret_puzzle("clues.txt")[0]) for _ in range(30)}
check("puzzles differ from game to game", len(orders) > 10)

# ---- Player ----
t = {"now": 100.0}
p = Player("Asha", clock=lambda: t["now"])
p.start_timer(); t["now"] = 195.0; p.add_penalty()
check("Time 95 s + penalty 10 s = escape time 105 s", (p.finish(), p.time_taken, p.penalties) == (105, 95, 10))

# ---- Leaderboard ----
with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "lb.csv")
    check("missing leaderboard -> empty list and friendly text",
          leaderboard.load_scores(path) == [] and "No scores yet" in leaderboard.board_text([]))
    for i, secs in enumerate([300, 120, 90, 250, 90, 400, 60]):
        q = Player(f"P{i}"); q.time_taken, q.penalties, q.escape_time = secs, 0, secs
        leaderboard.save_score(path, q, datetime(2026, 12, 1 + i, 10, 0))
    scores = leaderboard.load_scores(path)
    top = leaderboard.top_scores(scores)
    check("7 saved, top 5 shown fastest first: 60, 90, 90, 120, 250", [s["escape_time"] for s in top] == [60, 90, 90, 120, 250])
    check("tie (90 s) goes to the earlier date", [s["name"] for s in top[1:3]] == ["P2", "P4"])
    check("dates are saved", all(re.match(r"2026-12-0\d", s["date"]) for s in top))
    check("rank_for(100) = 4, rank_for(500) = 8", leaderboard.rank_for(scores, 100) == 4 and leaderboard.rank_for(scores, 500) == 8)
    with open(path, "a") as f:
        f.write("broken,row\nX,notanumber,1,1,2026-01-01\n")
    check("corrupt rows are skipped", len(leaderboard.load_scores(path)) == 7)

# ---- Full games, played automatically ----
with tempfile.TemporaryDirectory() as d:
    board = os.path.join(d, "lb.csv")

    def result(out):
        m = re.search(r"Time: (\d+) s Penalty: (\d+) s Escape time: (\d+) s", out)
        return tuple(int(x) for x in m.groups())

    out = autoplay(["1", "3"], seed=1, board_path=board)
    tk, pen, esc = result(out)
    check("perfect game: 'You escaped!', no penalty, escape = time", "You escaped!" in out and pen == 0 and esc == tk)
    check("score saved after escape", len(leaderboard.load_scores(board)) == 1)

    out = autoplay(["1", "3"], seed=2, mistakes={1: "wrong", 2: "invalid", 3: "wrong", 4: "wrong"}, board_path=board)
    tk, pen, esc = result(out)
    check("4 mistakes (wrong and invalid) -> 40 s penalty, escape = time + penalty", pen == 40 and esc == tk + 40)
    check("'Wrong.' and 'Invalid input.' messages both shown", "Wrong. 10-second penalty." in out and "Invalid input." in out)

    out = autoplay(["1", "3"], seed=3, quit_in_room=2, board_path=board)
    check("quit in room 2 -> 'No score saved' and nothing added", "No score saved" in out and len(leaderboard.load_scores(board)) == 2)
    check("doors open in order (quit in room 2 never reaches room 3)", "ROOM 2" in out and "ROOM 3" not in out)

    out = autoplay(["9", "abc", "", "2", "3"], seed=4, board_path=os.path.join(d, "none.csv"))
    check("invalid menu choices are rejected, empty leaderboard handled",
          out.count("Invalid choice. Please enter 1, 2 or 3.") == 3 and "No scores yet" in out)

    out = autoplay(["1", "3"], seed=5, board_path=board, name_script=["", "x" * 25, "Rohan"])
    check("empty and over-long names are rejected", "Name cannot be empty." in out and "20 characters" in out)

    out = autoplay(["1", "3"], seed=6, board_path=board, clue_path=os.path.join(d, "gone.txt"))
    check("game still completes when clues.txt is missing", "built-in clues" in out and "You escaped!" in out)

check("all 4 rooms appear in a game", all(f"ROOM {i}" in out for i in range(1, 5)))
width = max(len(n) for n, _ in rows)
for name, res in rows:
    print(f"{name:<{width}}  {res}")
print(f"\n{len(rows)} checks - all passed.")

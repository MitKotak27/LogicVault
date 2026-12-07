"""Plays LogicVault automatically, for testing and for making demo runs.

It reads each puzzle from the text the game printed and works out the answer on its own
(it does not call the game's answer functions). A simulated clock advances a few seconds per
answer so scripted games get realistic times instead of 0 s.
"""
import builtins
import contextlib
import io
import random
import re

import main


def _last_room_text(out):
    return out[out.rfind("ROOM "):]


def solve(room, out):
    """Work out the correct answer for the room from the printed text."""
    text = _last_room_text(out)
    if room == 1:
        n = int(re.search(r"after (\d+)", text).group(1))
        c = n + 1
        while any(c % i == 0 for i in range(2, int(c ** 0.5) + 1)) or c < 2:
            c += 1
        return str(c)
    if room == 2:
        nums = [int(x) for x in re.findall(r"\d+", text.splitlines()[0].split(":", 1)[1])]
        return str(nums[-1] + nums[-2])
    if room == 3:
        for letter, a, b, c in re.findall(r"([A-C])\. \((\d+), (\d+), (\d+)\)", text):
            a, b, c = sorted((int(a), int(b), int(c)))
            if a * a + b * b == c * c:
                return letter
    if room == 4:
        words = re.search(r"The file contains: (.*)", text).group(1).split()
        for w in set(words):
            if words.count(w) == 3:
                return w
    raise AssertionError("could not solve room " + str(room))


def bad_answer(room, kind, out):
    """A deliberately wrong ('wrong') or invalid ('invalid') answer for the room."""
    if kind == "invalid":
        return "???"
    right = solve(room, out)
    if room in (1, 2):
        return str(int(right) + 1)
    if room == 3:
        return next(l for l in "ABC" if l != right)
    words = re.search(r"The file contains: (.*)", _last_room_text(out)).group(1).split()
    return next(w for w in words if w != right)


def autoplay(menu_script, name="Asha", mistakes=None, seed=0, think=(5, 14),
             board_path="leaderboard.csv", clue_path="clues.txt",
             quit_in_room=None, name_script=None):
    """Run main.main() with scripted menu choices. Returns everything the game printed.

    mistakes: {room_number: 'wrong' | 'invalid'} - one bad first answer in that room.
    """
    mistakes = dict(mistakes or {})
    random.seed(seed)
    rng = random.Random(seed * 7 + 1)
    clock_state = {"t": 0.0}
    menu_iter, name_iter = iter(menu_script), iter(name_script or [])
    done = set()
    buf = io.StringIO()

    def fake_input(prompt=""):
        print(prompt, end="")
        out = buf.getvalue()
        marks = {"menu": out.rfind("===== LOGICVAULT"), "name": out.rfind("Enter your name:"),
                 "room": out.rfind("ROOM ")}
        context = max(marks, key=marks.get)
        if context == "menu":
            answer = next(menu_iter)
        elif context == "name":
            answer = next(name_iter, name)
        else:
            room = int(out[marks["room"] + 5])
            clock_state["t"] += rng.uniform(*think)
            if quit_in_room == room:
                answer = "quit"
            elif room in mistakes and room not in done:
                done.add(room)
                answer = bad_answer(room, mistakes[room], out)
            else:
                answer = solve(room, out)
        print(answer)
        return answer

    real_input = builtins.input
    builtins.input = fake_input
    try:
        with contextlib.redirect_stdout(buf):
            main.main(clue_path=clue_path, board_path=board_path, clock=lambda: clock_state["t"])
    finally:
        builtins.input = real_input
    return buf.getvalue()

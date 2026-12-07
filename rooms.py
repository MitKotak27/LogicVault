"""User-defined module: the four rooms of LogicVault and their puzzle generators."""
import math
import random
import re
from functools import lru_cache

from player import PENALTY_SECONDS

LETTERS = ("A", "B", "C")

# Used only if clues.txt is missing or has no valid line
FALLBACK_CLUES = (
    "key door key lamp door key",
    "moon star moon sun star moon comet",
    "red blue green red blue red yellow",
)


class QuitGame(Exception):
    """Raised when the player types 'quit' (or input ends)."""


def ask():
    """Read one answer. 'quit' leaves the game from any room."""
    try:
        text = input(">> ").strip()
    except (EOFError, KeyboardInterrupt):
        raise QuitGame
    if text.lower() == "quit":
        raise QuitGame
    return text


def _solve(player, parse, correct):
    """Keep asking until the answer is right. Wrong or invalid answers cost a penalty."""
    while True:
        raw = ask()
        try:
            value = parse(raw)
        except ValueError as err:
            player.add_penalty()
            print(f"Invalid input. {err} {PENALTY_SECONDS}-second penalty.")
            continue
        if value == correct:
            print("Door opened!")
            return
        player.add_penalty()
        print(f"Wrong. {PENALTY_SECONDS}-second penalty.")


def _parse_int(text):
    try:
        return int(text)
    except ValueError:
        raise ValueError("Enter a whole number.")


# ---------------------------------------------------------------- Room 1: primes
def is_prime(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def next_prime(n):
    candidate = n + 1
    while not is_prime(candidate):
        candidate += 1
    return candidate


def room_prime(player):
    n = random.randint(10, 200)
    print(f"\nROOM 1: Enter the next prime number after {n}.")
    _solve(player, _parse_int, next_prime(n))


# ---------------------------------------------------------------- Room 2: Fibonacci
@lru_cache(maxsize=None)
def fib(n):
    """n-th Fibonacci number (fib(1) = fib(2) = 1), by recursion."""
    return 1 if n <= 2 else fib(n - 1) + fib(n - 2)


def make_fibonacci_puzzle():
    """Return (six_shown_terms, answer) starting at a random place in the sequence."""
    start = random.randint(1, 10)
    return [fib(i) for i in range(start, start + 6)], fib(start + 6)


def room_fibonacci(player):
    shown, answer = make_fibonacci_puzzle()
    print("\nROOM 2: " + ", ".join(str(x) for x in shown) + ", ?")
    _solve(player, _parse_int, answer)


# ---------------------------------------------------------------- Room 3: triangles
def is_right_angled(sides):
    a, b, c = sorted(sides)
    return a > 0 and a * a + b * b == c * c


def pythagorean_triples(limit=40):
    """All right-angled triples (a <= b < c <= limit) found with loops."""
    triples = []
    for a in range(3, limit):
        for b in range(a, limit):
            c = math.isqrt(a * a + b * b)
            if c <= limit and c * c == a * a + b * b:
                triples.append((a, b, c))
    return triples


def make_triangle_puzzle():
    """Return (three_options, letter_of_the_right_angled_one). Exactly one is right-angled."""
    right = random.choice(pythagorean_triples())
    options = {right}
    while len(options) < 3:
        if random.random() < 0.5:                      # a near miss of the right triple
            sides = list(right)
            sides[random.randrange(3)] += random.choice([-2, -1, 1, 2])
        else:                                           # a random triple
            sides = [random.randint(3, 25) for _ in range(3)]
        sides = tuple(sorted(sides))
        if sides[0] >= 1 and sides[0] + sides[1] > sides[2] and not is_right_angled(sides):
            options.add(sides)
    options = list(options)
    random.shuffle(options)
    return options, LETTERS[options.index(right)]


def _parse_letter(text):
    if text.upper() not in LETTERS:
        raise ValueError("Enter A, B or C.")
    return text.upper()


def room_triangle(player):
    options, answer = make_triangle_puzzle()
    print("\nROOM 3: Which is a right-angled triangle?")
    print(" ".join(f"{letter}. {sides}" for letter, sides in zip(LETTERS, options)))
    _solve(player, _parse_letter, answer)


# ---------------------------------------------------------------- Room 4: secret file
def count_words(text):
    """Dictionary of word -> how many times it appears (ignores case and punctuation)."""
    counts = {}
    for word in re.findall(r"[a-z']+", text.lower()):
        counts[word] = counts.get(word, 0) + 1
    return counts


def words_appearing(counts, times=3):
    return [word for word, n in counts.items() if n == times]


def load_clue_lines(path):
    """Read clues.txt and keep lines where exactly one word appears three times.
    Raises FileNotFoundError if the file is missing."""
    with open(path, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]
    return [line for line in lines if len(words_appearing(count_words(line))) == 1]


def make_secret_puzzle(path="clues.txt"):
    """Return (words_in_random_order, answer, used_fallback)."""
    used_fallback = False
    try:
        lines = load_clue_lines(path)
    except (FileNotFoundError, OSError):
        lines = []
    if not lines:
        lines, used_fallback = list(FALLBACK_CLUES), True
    words = random.choice(lines).split()
    random.shuffle(words)                                   # same line, different order each game
    answer = words_appearing(count_words(" ".join(words)))[0]
    return words, answer, used_fallback


def _parse_word(text):
    if not re.fullmatch(r"[A-Za-z']+", text):
        raise ValueError("Enter a single word (letters only).")
    return text.lower()


def room_secret_file(player, path="clues.txt"):
    words, answer, used_fallback = make_secret_puzzle(path)
    if used_fallback:
        print(f"\n(Clue file '{path}' is missing or empty - using built-in clues.)")
    print("\nROOM 4: The file contains: " + " ".join(words))
    print("Which word appears exactly three times?")
    _solve(player, _parse_word, answer)

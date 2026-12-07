"""Leaderboard: saved in a CSV file, top five fastest escapes."""
import csv
import os
from datetime import datetime

FIELDS = ["name", "escape_time", "time_taken", "penalty", "date"]


def load_scores(path):
    """Return all saved scores as a list of dicts. Missing file -> empty list. Bad rows are skipped."""
    scores = []
    try:
        with open(path, "r", newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                try:
                    scores.append({"name": row["name"],
                                   "escape_time": int(row["escape_time"]),
                                   "time_taken": int(row["time_taken"]),
                                   "penalty": int(row["penalty"]),
                                   "date": row["date"]})
                except (KeyError, TypeError, ValueError):
                    continue
    except FileNotFoundError:
        pass
    return scores


def save_score(path, player, when=None):
    """Append one finished game to the file (creates the file with a header if needed)."""
    when = when or datetime.now()
    is_new = not os.path.exists(path) or os.path.getsize(path) == 0
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(FIELDS)
        writer.writerow([player.name, player.escape_time, player.time_taken,
                         player.penalties, when.strftime("%Y-%m-%d %H:%M")])


def top_scores(scores, n=5):
    """Fastest first; ties go to the earlier date."""
    return sorted(scores, key=lambda s: (s["escape_time"], s["date"]))[:n]


def rank_for(scores, escape_time):
    """Position a new score would take (ties rank behind earlier scores)."""
    return 1 + sum(1 for s in scores if s["escape_time"] <= escape_time)


def board_text(scores):
    top = top_scores(scores)
    if not top:
        return "No scores yet. Be the first to escape!"
    lines = ["===== TOP 5 FASTEST ESCAPES =====",
             f"{'Rank':<6}{'Player':<22}{'Escape time':>12}   Date"]
    for i, s in enumerate(top, 1):
        lines.append(f"{i:<6}{s['name']:<22}{str(s['escape_time']) + ' s':>12}   {s['date'][:10]}")
    return "\n".join(lines)

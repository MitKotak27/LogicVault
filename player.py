"""Player class: name, penalties and escape time."""
import time

PENALTY_SECONDS = 10


class Player:
    def __init__(self, name, clock=time.perf_counter):
        self.name = name
        self.penalties = 0          # total penalty seconds
        self.time_taken = None      # real seconds from start to escape
        self.escape_time = None     # time_taken + penalties
        self._clock = clock
        self._start = None

    def start_timer(self):
        self._start = self._clock()

    def add_penalty(self):
        self.penalties += PENALTY_SECONDS

    def finish(self):
        self.time_taken = int(round(self._clock() - self._start))
        self.escape_time = self.time_taken + self.penalties
        return self.escape_time

"""Lottery games: number generation, printing and the past draw check."""

import functools
import json
import random
import urllib.request

SIZE = 5
MIN_NUM = 1


@functools.lru_cache(maxsize=None)
def load_history(url, count):
    """Return the main numbers of every past draw, or None if the download failed.

    count is how many of the listed numbers are main numbers. The result is
    cached, so each game downloads its history at most once per run.
    """
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            draws = json.load(response)

        # Powerball lists its bonus ball after the main numbers, so take only the first ones
        return [
            frozenset(int(n) for n in draw["winning_numbers"].split()[:count])
            for draw in draws
        ]
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        print("Could not download past draws, so cards are not checked against them.")
        return None


class LotteryCard:
    """Base class for all ball lottery games."""

    card_type = ""
    bonus_name = "Bonus"
    max_num = 0
    history_url = ""
    history_count = SIZE

    def __init__(self):
        self.nums = []
        self.bonus_number = 0

    def generate_numbers(self):
        self.nums = sorted(random.sample(range(MIN_NUM, self.max_num + 1), SIZE))
        self.bonus_number = self.generate_bonus()

    def generate_bonus(self):
        raise NotImplementedError

    def is_dupe(self):
        """True if all of this card's main numbers were in a past draw, ignoring the bonus.

        False if the past draws could not be downloaded.
        """
        history = load_history(self.history_url, self.history_count)
        return history is not None and any(set(self.nums) <= draw for draw in history)

    def print_card(self):
        numbers = " ".join(f"{n:<2}" for n in self.nums)
        print(f"{self.card_type}: {numbers} | {self.bonus_name}: {self.bonus_number}")


class Lotto(LotteryCard):
    card_type = "Lotto"
    max_num = 59
    history_url = "https://data.ny.gov/resource/6nbc-h7bj.json?$limit=5000&$order=draw_date"
    history_count = 6  # New York Lotto draws 6 main numbers, one more than this card holds

    def generate_bonus(self):
        # Drawn from the same balls, so it cannot repeat a main number
        return random.choice(
            [n for n in range(MIN_NUM, self.max_num + 1) if n not in self.nums]
        )


class Powerball(LotteryCard):
    card_type = "Powerball"
    bonus_name = "Power Ball"
    max_num = 69
    history_url = "https://data.ny.gov/resource/d6yy-54nr.json?$limit=5000&$order=draw_date"

    def generate_bonus(self):
        return random.randint(1, 26)


class MegaMillions(LotteryCard):
    card_type = "Mega Millions"
    bonus_name = "Mega Ball"
    max_num = 70
    history_url = "https://data.ny.gov/resource/5xaw-6ayf.json?$limit=5000&$order=draw_date"

    def generate_bonus(self):
        return random.randint(1, 24)

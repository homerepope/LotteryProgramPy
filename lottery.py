"""Lottery games: number generation, printing and the past draw check.

How the pieces fit together:
  * load_history downloads the past winning numbers for one game.
  * LotteryCard holds everything the three games have in common.
  * Lotto, Powerball and MegaMillions each fill in what makes them different.
"""

# Modules that come with Python, so there is nothing to install
import functools       # provides lru_cache, which remembers a function's result
import json            # turns the downloaded text into Python lists and dictionaries
import random          # picks the random numbers
import urllib.request  # downloads from the internet

# Names in capitals are constants: values that are not meant to change
SIZE = 5      # how many main numbers are on a card
MIN_NUM = 1   # the lowest ball in every game


# The line starting with @ is a "decorator". It changes how the function below
# behaves: the first call with a given url and count does the work and saves the
# result. Later calls with the same values get the saved result straight away.
# That is why each history is downloaded only once, however many cards you make.
@functools.lru_cache(maxsize=None)
def load_history(url, count):
    """Return the main numbers of every past draw, or None if the download failed.

    count is how many of the listed numbers are main numbers. The result is
    cached, so each game downloads its history at most once per run.
    """
    # "try" runs the code and, if something goes wrong, jumps to "except"
    try:
        # Open the web address, giving up after 10 seconds.
        # "with" closes the connection automatically when the block ends.
        with urllib.request.urlopen(url, timeout=10) as response:
            # draws is a list with one dictionary per past draw, for example:
            # {"draw_date": "...", "winning_numbers": "03 18 30 42 65", ...}
            draws = json.load(response)

        # Build a list with one set of numbers per draw. Read it inside out:
        #   draw["winning_numbers"]  the text "03 18 30 42 65"
        #   .split()                 cut at spaces: ["03", "18", "30", "42", "65"]
        #   [:count]                 keep only the first "count" items
        #   int(n)                   turn the text "03" into the number 3
        #   frozenset(...)           a set (order does not matter) that cannot change
        # Powerball lists its bonus ball after the main numbers, so take only the first ones
        return [
            frozenset(int(n) for n in draw["winning_numbers"].split()[:count])
            for draw in draws
        ]
    # These cover a failed connection and data that is not in the expected shape
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        print("Could not download past draws, so cards are not checked against them.")
        return None  # None means "there is no history to check against"


class LotteryCard:
    """Base class for all ball lottery games."""

    # A class is a template for making objects. These values are placeholders
    # that each game below replaces with its own.
    card_type = ""         # name printed at the start of a card
    bonus_name = "Bonus"   # what the game calls its extra number
    max_num = 0            # highest main ball
    history_url = ""       # where the past draws are downloaded from
    history_count = SIZE   # how many main numbers each past draw has

    # __init__ runs when a new card is created. "self" means "this card".
    def __init__(self):
        self.nums = []          # the main numbers, empty until generated
        self.bonus_number = 0   # the bonus number

    def generate_numbers(self):
        """Fill the card with new random numbers."""
        # range stops just before its second value, hence the + 1.
        # random.sample picks SIZE different numbers, so there are no repeats,
        # and sorted puts them in order from low to high.
        self.nums = sorted(random.sample(range(MIN_NUM, self.max_num + 1), SIZE))
        self.bonus_number = self.generate_bonus()

    def generate_bonus(self):
        # Each game picks its bonus differently, so each must write its own.
        # This line raises an error if a game forgets to.
        raise NotImplementedError

    def is_dupe(self):
        """True if all of this card's main numbers were in a past draw, ignoring the bonus.

        False if the past draws could not be downloaded.
        """
        history = load_history(self.history_url, self.history_count)
        # set(self.nums) <= draw asks: "is every number on my card in this draw?"
        # any(...) is True as soon as one past draw answers yes.
        return history is not None and any(set(self.nums) <= draw for draw in history)

    def print_card(self):
        """Show the card on one line."""
        # f"..." is an f-string: whatever is inside {} is replaced by its value.
        # {n:<2} pads each number to 2 characters, aligned left, so columns line up.
        # " ".join glues the pieces together with a space between them.
        numbers = " ".join(f"{n:<2}" for n in self.nums)
        print(f"{self.card_type}: {numbers} | {self.bonus_name}: {self.bonus_number}")


# "class Lotto(LotteryCard)" means Lotto gets everything LotteryCard has
# (this is called inheritance) and only states what is different.
class Lotto(LotteryCard):
    card_type = "Lotto"
    max_num = 59
    history_url = "https://data.ny.gov/resource/6nbc-h7bj.json?$limit=5000&$order=draw_date"
    history_count = 6  # New York Lotto draws 6 main numbers, one more than this card holds

    def generate_bonus(self):
        # Drawn from the same balls, so it cannot repeat a main number
        # The [...] builds a list of the balls not already on the card,
        # and random.choice picks one of them.
        return random.choice(
            [n for n in range(MIN_NUM, self.max_num + 1) if n not in self.nums]
        )


class Powerball(LotteryCard):
    card_type = "Powerball"
    bonus_name = "Power Ball"
    max_num = 69
    history_url = "https://data.ny.gov/resource/d6yy-54nr.json?$limit=5000&$order=draw_date"

    def generate_bonus(self):
        # The Power Ball comes from its own set of balls, 1 to 26.
        # Unlike range, randint includes both ends.
        return random.randint(1, 26)


class MegaMillions(LotteryCard):
    card_type = "Mega Millions"
    bonus_name = "Mega Ball"
    max_num = 70
    history_url = "https://data.ny.gov/resource/5xaw-6ayf.json?$limit=5000&$order=draw_date"

    def generate_bonus(self):
        # The Mega Ball also has its own set, 1 to 24
        return random.randint(1, 24)

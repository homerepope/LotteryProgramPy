"""Console entry point for the lottery program.

This file talks to the user. The rules of each game are in lottery.py.
Run it with: python3 main.py
"""

import time  # comes with Python; used to measure how long the cards take

# Bring in the three game classes from lottery.py
from lottery import Lotto, MegaMillions, Powerball

# A dictionary that links the menu number to the game it stands for
GAMES = {1: Lotto, 2: Powerball, 3: MegaMillions}
BANNER = "$" * 53  # repeats "$" 53 times to draw a line


def ask_number(prompt, error, is_valid):
    """Keep asking until the user types a whole number that is allowed.

    prompt   - the question to show
    error    - the message to show after a bad answer
    is_valid - a function that returns True if the number is acceptable
    """
    while True:  # loop forever, until "return" leaves the function
        try:
            # input shows the question and reads text; int turns it into a number
            value = int(input(prompt))
        except ValueError:
            value = None  # the text was not a whole number
        if value is not None and is_valid(value):
            return value
        print(error)


def main():
    """Show the menu, ask the questions and print the cards."""
    print(BANNER)
    print("Welcome to the Lottery Program LETS GET LUCKY")
    print()  # an empty line

    print("Which Game would you like to play?")
    print("1. Lotto")
    print("2. PowerBall")
    print("3. MegaMillions")

    game_choice = ask_number(
        "Enter choice (1-3): ",
        "Invalid selection. Please enter 1, 2 or 3.",
        # A lambda is a tiny unnamed function. This one checks that n is on the menu.
        lambda n: n in GAMES,
    )
    cards_to_generate = ask_number(
        "How many cards do you want to play: ",
        "Invalid number. Please enter a positive integer.",
        lambda n: n > 0,
    )

    # perf_counter is a precise stopwatch. One reading means nothing by itself,
    # but the difference between two readings is the seconds that passed.
    # It starts after the questions, so time spent typing is not counted.
    start = time.perf_counter()

    # Repeat once per card. "_" is the usual name for a counter that is not used.
    for _ in range(cards_to_generate):
        # Look up the chosen class, then add () to create a card from it
        card = GAMES[game_choice]()
        card.generate_numbers()

        # Replace any card that has already been drawn
        while card.is_dupe():
            card.generate_numbers()

        card.print_card()

    # Includes downloading the past draws, which happens with the first card
    elapsed = time.perf_counter() - start
    print()
    # :.3f shows 3 digits after the decimal point
    print(f"Total time to generate {cards_to_generate} card(s): {elapsed:.3f} seconds")

    print(BANNER)


# True only when this file is run directly, not when another file imports it
if __name__ == "__main__":
    try:
        main()
    # Ctrl+D (end of input) or Ctrl+C: finish quietly instead of showing an error
    except (EOFError, KeyboardInterrupt):
        print()

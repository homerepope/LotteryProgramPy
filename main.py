"""Console entry point for the lottery program."""

from lottery import Lotto, MegaMillions, Powerball

GAMES = {1: Lotto, 2: Powerball, 3: MegaMillions}
BANNER = "$" * 53


def ask_number(prompt, error, is_valid):
    while True:
        try:
            value = int(input(prompt))
        except ValueError:
            value = None
        if value is not None and is_valid(value):
            return value
        print(error)


def main():
    print(BANNER)
    print("Welcome to the Lottery Program LETS GET LUCKY")
    print()

    print("Which Game would you like to play?")
    print("1. Lotto")
    print("2. PowerBall")
    print("3. MegaMillions")

    game_choice = ask_number(
        "Enter choice (1-3): ",
        "Invalid selection. Please enter 1, 2 or 3.",
        lambda n: n in GAMES,
    )
    cards_to_generate = ask_number(
        "How many games do you want to play: ",
        "Invalid number. Please enter a positive integer.",
        lambda n: n > 0,
    )

    for _ in range(cards_to_generate):
        card = GAMES[game_choice]()
        card.generate_numbers()

        # Replace any card that has already been drawn
        while card.is_dupe():
            card.generate_numbers()

        card.print_card()

    print(BANNER)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()

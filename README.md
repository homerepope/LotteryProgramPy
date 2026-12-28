# LotteryProgramPy

A Python console app that generates random number cards for Lotto, Powerball and Mega Millions, and replaces cards that match a past winning draw.

## Run it

```bash
python3 main.py
```

It uses only the standard library. An internet connection is needed to check cards against New York's published draw history (data.ny.gov). Without one, the program prints a warning and shows the cards unchecked.

## Games

| Game | Main numbers | Bonus number | A card is replaced when |
|---|---|---|---|
| Lotto | 5 from 1–59 | 1–59, different from the main numbers | All 5 numbers are among the 6 main numbers of a past draw |
| Powerball | 5 from 1–69 | 1–26 | Its 5 main numbers match a past draw |
| Mega Millions | 5 from 1–70 | 1–24 | Its 5 main numbers match a past draw |

New York Lotto draws 6 main numbers, but this program's Lotto card has 5.

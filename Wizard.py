#!/usr/bin/env python3
# Assistant for solving Wordles on-line using output files from Wordle.py
# by Curt McDowell <coder@fishlet.com>

import sys
import random
import re
import argparse

CHAINS_FNAME_DEFAULT = "run_all/adieu_default.txt"

def load_chains(fname):
    chains = []
    try:
        with open(fname) as fh:
            for line in fh:
                # Skip info lines (keep FAIL lines)
                if re.match(r'^\[.*\]', line.strip()):
                    chain = []
                    for match in re.finditer(r"'([a-z]{5})'", line):
                        chain.append(match.group(1))
                    chains.append(chain)
    except IOError as e:
        print(f'{e}\nCould not load chains from "{fname}"')
        return []
    print(f"Loaded {len(chains)} chains")
    return chains

# Return True if answer satisfies clue resulting from guess
def satisfies(answer, clue, guess):
    unused = answer

    # Green: letter must be in the correct position in the answer
    for c, a in zip(clue, answer):
        if c.isupper():
            if c.lower() != a:
                return False
            unused = unused.replace(c.lower(), "", 1)

    # Yellow: letter must be somewhere in the non-green letters
    # of the answer, but not in the correct position
    for c, a in zip(clue, answer):
        if c.islower():
            if c == a or c not in unused:
                return False
            unused = unused.replace(c, "", 1)

    # Grey: guess letter must not be anywhere in the answer
    # once green and yellow letters have been used up
    for c, g in zip(clue, guess):
        if c == '.' and g in unused:
            return False

    return True

# Interactive solver
def wizard(chains):
    for guess_ord in ['1st', '2nd', '3rd', '4th', '5th', '6th',
                      '7th', '8th', '9th', '10th', '11th', '12th']:
        # Pick a guess randomly from the remaining chains
        if len(chains) == 0:
            print("I have no more guesses!")
            break

        if len(chains) == 1:
            print(f"My {guess_ord} and final guess: {chains[0][-1]}")
            break

        guess = random.choice(chains)[0]

        print(f"My {guess_ord} guess: {guess}")

        # Prompt the user for a clue
        while True:
            clue = input("What clue resulted? ").strip()

            if not clue:
                print("Quit. Thanks for playing!")
                return

            if re.fullmatch(r'[A-Z]{5}', clue):
                print("Glad I could help!")
                return

            if re.fullmatch(r'[a-zA-Z.]{5}', clue):
                break

            print("Invalid input. The clue should be 5 characters long and contain only")
            print("the letters A-Z for green, a-z for yellow, and periods (.) for gray.")
            print("An example clue would be: A..w. (A=green, w=yellow, .=gray).")

        # Remove guess word from start of remaining chains (if not the only word)
        chains = [chain if len(chain) < 2 else chain[1 :] for chain in chains]

        # Filter chains to keep only those whose answer (last word) satisfies the clue
        chains = [chain for chain in chains if satisfies(chain[-1], clue, guess)]

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Wordle solving assistant")

    parser.add_argument('--chainfile', '-f', type=str, default=CHAINS_FNAME_DEFAULT,
                        help=f"Name of chain file (default: {CHAINS_FNAME_DEFAULT})")
    parser.add_argument('--randword', '-r', action='store_true',
                        help="Print a random answer word (useful for testing)")

    args = parser.parse_args()

    chains = load_chains(args.chainfile)

    if args.randword:
        print(f"{random.choice(chains)[-1]}")
    else:
        wizard(chains)

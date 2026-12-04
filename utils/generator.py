# utils/generator.py
import random

# Убраны буквы 'j' и 'f'
CONSONANTS = "bcdghklmnpqrstvwxyz"
VOWELS = "aeiou"

def generate_username(length: int) -> str:
    if length == 5:
        patterns = [
            [0, 1, 0, 0, 1],  # C V C C V
            [0, 1, 0, 1, 0],  # C V C V C
            [1, 0, 0, 1, 0],  # V C C V C
            [0, 0, 1, 0, 1],  # C C V C V
        ]
        pattern = random.choice(patterns)
        name = ""
        for p in pattern:
            if p == 0:
                name += random.choice(CONSONANTS)
            else:
                name += random.choice(VOWELS)
        return name

    name = ""
    while len(name) < length:
        if len(name) % 2 == 0:
            name += random.choice(CONSONANTS)
        else:
            name += random.choice(VOWELS)
    return name[:length]

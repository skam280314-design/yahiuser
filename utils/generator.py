# utils/generator.py
import random

# Убраны буквы 'j' и 'f'
CONSONANTS = "bcdghklmnpqrstvwxyz"
VOWELS = "aeiou"

def generate_username(length: int) -> str:
    if length == 5:
        patterns = [
            [0, 1, 0, 0, 1],
            [0, 1, 0, 1, 0],
            [1, 0, 0, 1, 0],
            [0, 0, 1, 0, 1],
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

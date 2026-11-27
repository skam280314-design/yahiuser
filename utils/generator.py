# utils/generator.py
import random

CONSONANTS = "bcdfghjklmnpqrstvwxyz"
VOWELS = "aeiou"

def generate_username(length: int) -> str:
    if length == 5:
        # Для 5 букв используем паттерн: Согласная-Гласная-Согласная-Согласная-Гласная
        # Примеры: krast, vorni, trelo
        patterns = [
    [0, 1, 0, 1, 1],  # CVCVV — например, "maria"
    [0, 1, 0, 1, 0],  # CVCVC — например, "karam"
    [1, 0, 0, 1, 0],  # VCCVC — например, "altar"
    [0, 0, 1, 0, 1],  # CCVCV — например, "slava"
]
        pattern = random.choice(patterns)
        name = ""
        for p in pattern:
            if p == 0:
                name += random.choice(CONSONANTS)
            else:
                name += random.choice(VOWELS)
        return name
    
    # Для 6 букв оставляем старую логику (чередование)
    name = ""
    while len(name) < length:
        if len(name) % 2 == 0:
            name += random.choice(CONSONANTS)
        else:
            name += random.choice(VOWELS)
    return name[:length]
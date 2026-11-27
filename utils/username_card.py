from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


VOWELS = set("aeiou")


def evaluate_username(name: str) -> dict[str, int]:
    """
    Рассчитывает условные оценки от 0 до 100:

    score       — общий балл;
    rarity      — условная редкость;
    liquidity   — условная привлекательность;
    readability — читаемость.
    """
    name = name.lower()
    length = len(name)

    if length == 0:
        return {
            "score": 0,
            "rarity": 0,
            "liquidity": 0,
            "readability": 0,
        }

    vowels = sum(char in VOWELS for char in name)
    vowel_ratio = vowels / length

    # Читаемость: учитываем баланс гласных и согласных,
    # длинные группы согласных и одинаковые буквы подряд.
    readability = 100

    if vowels == 0:
        readability -= 35
    elif vowel_ratio < 0.15 or vowel_ratio > 0.70:
        readability -= 18

    consonant_run = 0
    longest_consonant_run = 0

    for char in name:
        if char.isalpha() and char not in VOWELS:
            consonant_run += 1
            longest_consonant_run = max(
                longest_consonant_run,
                consonant_run,
            )
        else:
            consonant_run = 0

    readability -= max(0, longest_consonant_run - 2) * 15

    repeated_letters = sum(
        name[index] == name[index - 1]
        for index in range(1, length)
    )

    readability -= repeated_letters * 18
    readability = max(0, min(100, readability))

    # Редкость — условная оценка.
    # Короткие ники и некоторые редкие буквы повышают балл.
    if length == 5:
        rarity = 76
    elif length == 6:
        rarity = 59
    else:
        rarity = max(20, 80 - length * 4)

    rarity += sum(char in "jqxz" for char in name) * 5
    rarity += repeated_letters * 3
    rarity = max(0, min(100, rarity))

    # Ликвидность — условная привлекательность по длине,
    # читаемости и отсутствию повторяющихся букв.
    if length == 5:
        liquidity = 72
    elif length == 6:
        liquidity = 62
    else:
        liquidity = max(20, 90 - length * 5)

    liquidity += (readability - 70) * 0.35
    liquidity -= repeated_letters * 8
    liquidity = max(0, min(100, round(liquidity)))

    # Итоговый балл — взвешенное среднее трёх показателей.
    score = round(
        readability * 0.40
        + liquidity * 0.35
        + rarity * 0.25
    )

    return {
        "score": score,
        "rarity": rarity,
        "liquidity": liquidity,
        "readability": readability,
    }


def _load_font(size: int):
    """Загружает шрифт, поддерживающий кириллицу."""
    candidates = [
        # Linux
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",

        # Windows
        "C:/Windows/Fonts/arial.ttf",

        # macOS
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]

    for font_path in candidates:
        if Path(font_path).exists():
            return ImageFont.truetype(font_path, size)

    # Запасной вариант, если ни один шрифт не найден.
    return ImageFont.load_default()


def make_username_card(name: str, metrics: dict[str, int]) -> bytes:
    """Создаёт PNG-карточку и возвращает её содержимое в виде bytes."""
    width = 1080
    height = 620

    image = Image.new("RGB", (width, height), "#101828")
    draw = ImageDraw.Draw(image)

    # Градиентный фон.
    top_color = (19, 34, 63)
    bottom_color = (34, 20, 65)

    for y in range(height):
        ratio = y / height

        color = tuple(
            round(
                top_color[channel] * (1 - ratio)
                + bottom_color[channel] * ratio
            )
            for channel in range(3)
        )

        draw.line((0, y, width, y), fill=color)

    # Основная рамка карточки.
    draw.rounded_rectangle(
        (42, 42, width - 42, height - 42),
        radius=32,
        fill="#17243b",
        outline="#344564",
        width=2,
    )

    title_font = _load_font(34)
    name_font = _load_font(88)
    label_font = _load_font(25)
    value_font = _load_font(36)
    note_font = _load_font(19)

    draw.text(
        (82, 76),
        "YahiUser  ·  ОЦЕНКА ЮЗЕРНЕЙМА",
        font=title_font,
        fill="#a9c7ff",
    )

    draw.text(
        (82, 145),
        f"@{name}",
        font=name_font,
        fill="#ffffff",
    )

    draw.text(
        (84, 265),
        f"Общий балл: {metrics['score']} / 100",
        font=value_font,
        fill="#74e0b5",
    )

    cards = [
        ("Редкость", metrics["rarity"]),
        ("Ликвидность*", metrics["liquidity"]),
        ("Читаемость", metrics["readability"]),
    ]

    card_width = 285
    card_height = 125
    gap = 24
    start_x = 82
    card_y = 350

    for index, (label, value) in enumerate(cards):
        x = start_x + index * (card_width + gap)

        draw.rounded_rectangle(
            (
                x,
                card_y,
                x + card_width,
                card_y + card_height,
            ),
            radius=20,
            fill="#223451",
        )

        draw.text(
            (x + 20, card_y + 18),
            label,
            font=label_font,
            fill="#c8d5e8",
        )

        draw.text(
            (x + 20, card_y + 58),
            f"{value} / 100",
            font=value_font,
            fill="#ffffff",
        )

    draw.text(
        (82, 520),
        "* Ликвидность — условная оценка, не рыночная цена.",
        font=note_font,
        fill="#9aabc3",
    )

    output = BytesIO()
    image.save(output, format="PNG")

    return output.getvalue()

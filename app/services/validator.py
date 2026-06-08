import logging

logger = logging.getLogger(__name__)

# Complete surah data: number → (name_en, name_ar, verse_count)
SURAH_DATA: dict[int, tuple[str, str, int]] = {
    1: ("Al-Fatiha", "الفاتحة", 7),
    2: ("Al-Baqara", "البقرة", 286),
    3: ("Al-Imran", "آل عمران", 200),
    4: ("An-Nisa", "النساء", 176),
    5: ("Al-Maida", "المائدة", 120),
    6: ("Al-Anam", "الأنعام", 165),
    7: ("Al-Araf", "الأعراف", 206),
    8: ("Al-Anfal", "الأنفال", 75),
    9: ("At-Tawba", "التوبة", 129),
    10: ("Yunus", "يونس", 109),
    11: ("Hud", "هود", 123),
    12: ("Yusuf", "يوسف", 111),
    13: ("Ar-Rad", "الرعد", 43),
    14: ("Ibrahim", "إبراهيم", 52),
    15: ("Al-Hijr", "الحجر", 99),
    16: ("An-Nahl", "النحل", 128),
    17: ("Al-Isra", "الإسراء", 111),
    18: ("Al-Kahf", "الكهف", 110),
    19: ("Maryam", "مريم", 98),
    20: ("Ta-Ha", "طه", 135),
    21: ("Al-Anbiya", "الأنبياء", 112),
    22: ("Al-Hajj", "الحج", 78),
    23: ("Al-Muminun", "المؤمنون", 118),
    24: ("An-Nur", "النور", 64),
    25: ("Al-Furqan", "الفرقان", 77),
    26: ("Ash-Shuara", "الشعراء", 227),
    27: ("An-Naml", "النمل", 93),
    28: ("Al-Qasas", "القصص", 88),
    29: ("Al-Ankabut", "العنكبوت", 69),
    30: ("Ar-Rum", "الروم", 60),
    31: ("Luqman", "لقمان", 34),
    32: ("As-Sajda", "السجدة", 30),
    33: ("Al-Ahzab", "الأحزاب", 73),
    34: ("Saba", "سبأ", 54),
    35: ("Fatir", "فاطر", 45),
    36: ("Ya-Sin", "يس", 83),
    37: ("As-Saffat", "الصافات", 182),
    38: ("Sad", "ص", 88),
    39: ("Az-Zumar", "الزمر", 75),
    40: ("Ghafir", "غافر", 85),
    41: ("Fussilat", "فصلت", 54),
    42: ("Ash-Shura", "الشورى", 53),
    43: ("Az-Zukhruf", "الزخرف", 89),
    44: ("Ad-Dukhan", "الدخان", 59),
    45: ("Al-Jathiya", "الجاثية", 37),
    46: ("Al-Ahqaf", "الأحقاف", 35),
    47: ("Muhammad", "محمد", 38),
    48: ("Al-Fath", "الفتح", 29),
    49: ("Al-Hujurat", "الحجرات", 18),
    50: ("Qaf", "ق", 45),
    51: ("Adh-Dhariyat", "الذاريات", 60),
    52: ("At-Tur", "الطور", 49),
    53: ("An-Najm", "النجم", 62),
    54: ("Al-Qamar", "القمر", 55),
    55: ("Ar-Rahman", "الرحمن", 78),
    56: ("Al-Waqia", "الواقعة", 96),
    57: ("Al-Hadid", "الحديد", 29),
    58: ("Al-Mujadila", "المجادلة", 22),
    59: ("Al-Hashr", "الحشر", 24),
    60: ("Al-Mumtahana", "الممتحنة", 13),
    61: ("As-Saf", "الصف", 14),
    62: ("Al-Jumuah", "الجمعة", 11),
    63: ("Al-Munafiqun", "المنافقون", 11),
    64: ("At-Taghabun", "التغابن", 18),
    65: ("At-Talaq", "الطلاق", 12),
    66: ("At-Tahrim", "التحريم", 12),
    67: ("Al-Mulk", "الملك", 30),
    68: ("Al-Qalam", "القلم", 52),
    69: ("Al-Haqqah", "الحاقة", 52),
    70: ("Al-Maarij", "المعارج", 44),
    71: ("Nuh", "نوح", 28),
    72: ("Al-Jinn", "الجن", 28),
    73: ("Al-Muzzammil", "المزمل", 20),
    74: ("Al-Muddaththir", "المدثر", 56),
    75: ("Al-Qiyamah", "القيامة", 40),
    76: ("Al-Insan", "الإنسان", 31),
    77: ("Al-Mursalat", "المرسلات", 50),
    78: ("An-Naba", "النبأ", 40),
    79: ("An-Naziat", "النازعات", 46),
    80: ("Abasa", "عبس", 42),
    81: ("At-Takwir", "التكوير", 29),
    82: ("Al-Infitar", "الانفطار", 19),
    83: ("Al-Mutaffifin", "المطففين", 36),
    84: ("Al-Inshiqaq", "الانشقاق", 25),
    85: ("Al-Buruj", "البروج", 22),
    86: ("At-Tariq", "الطارق", 17),
    87: ("Al-Ala", "الأعلى", 19),
    88: ("Al-Ghashiyah", "الغاشية", 26),
    89: ("Al-Fajr", "الفجر", 30),
    90: ("Al-Balad", "البلد", 20),
    91: ("Ash-Shams", "الشمس", 15),
    92: ("Al-Layl", "الليل", 21),
    93: ("Ad-Duha", "الضحى", 11),
    94: ("Ash-Sharh", "الشرح", 8),
    95: ("At-Tin", "التين", 8),
    96: ("Al-Alaq", "العلق", 19),
    97: ("Al-Qadr", "القدر", 5),
    98: ("Al-Bayyinah", "البينة", 8),
    99: ("Az-Zalzalah", "الزلزلة", 8),
    100: ("Al-Adiyat", "العاديات", 11),
    101: ("Al-Qariah", "القارعة", 11),
    102: ("At-Takathur", "التكاثر", 8),
    103: ("Al-Asr", "العصر", 3),
    104: ("Al-Humazah", "الهمزة", 9),
    105: ("Al-Fil", "الفيل", 5),
    106: ("Quraysh", "قريش", 4),
    107: ("Al-Maun", "الماعون", 7),
    108: ("Al-Kawthar", "الكوثر", 3),
    109: ("Al-Kafirun", "الكافرون", 6),
    110: ("An-Nasr", "النصر", 3),
    111: ("Al-Masad", "المسد", 5),
    112: ("Al-Ikhlas", "الإخلاص", 4),
    113: ("Al-Falaq", "الفلق", 5),
    114: ("An-Nas", "الناس", 6),
}

RECITERS: dict[int, str] = {
    1: "AbdelBaset",
    2: "Mishary",
    3: "Maher",
    4: "Sudais",
    5: "Husary",
}


def validate_surah_number(surah_number: int) -> bool:
    return 1 <= surah_number <= 114


def get_verse_count(surah_number: int) -> int | None:
    data = SURAH_DATA.get(surah_number)
    return data[2] if data else None


def validate_verse_number(surah_number: int, verse_number: int) -> bool:
    max_verses = get_verse_count(surah_number)
    if max_verses is None:
        return False
    return 1 <= verse_number <= max_verses


def validate_reciter_id(reciter_id: int) -> bool:
    return reciter_id in RECITERS


def validate_parameters(action: str, params: dict) -> tuple[bool, dict, list[str]]:
    errors: list[str] = []

    if action == "audio_surah":
        surah = params.get("surah_number")
        if not isinstance(surah, int) or not validate_surah_number(surah):
            errors.append(f"Invalid surah_number: {surah}")
            params.pop("surah_number", None)

    elif action == "audio_verse":
        surah = params.get("surah_number")
        verse = params.get("verse_number")
        if not isinstance(surah, int) or not validate_surah_number(surah):
            errors.append(f"Invalid surah_number: {surah}")
        elif not isinstance(verse, int) or not validate_verse_number(surah, verse):
            errors.append(f"Invalid verse_number {verse} for surah {surah}")
            params.pop("verse_number", None)

    elif action == "audio_range":
        surah = params.get("surah_number")
        start = params.get("start_verse")
        end = params.get("end_verse")
        if not isinstance(surah, int) or not validate_surah_number(surah):
            errors.append(f"Invalid surah_number: {surah}")
        else:
            if not isinstance(start, int) or not validate_verse_number(surah, start):
                errors.append(f"Invalid start_verse {start} for surah {surah}")
                params.pop("start_verse", None)
            if not isinstance(end, int) or not validate_verse_number(surah, end):
                errors.append(f"Invalid end_verse {end} for surah {surah}")
                params.pop("end_verse", None)
            if isinstance(start, int) and isinstance(end, int) and start > end:
                errors.append(f"start_verse ({start}) > end_verse ({end})")

    elif action == "navigation":
        page = params.get("page")
        surah = params.get("surah_number")
        if page is not None and (not isinstance(page, int) or page < 1):
            errors.append(f"Invalid page: {page}")
            params.pop("page", None)
        if surah is not None and (not isinstance(surah, int) or not validate_surah_number(surah)):
            errors.append(f"Invalid surah_number: {surah}")
            params.pop("surah_number", None)

    elif action == "switch_reciter":
        reciter = params.get("reciter_id")
        if not isinstance(reciter, int) or not validate_reciter_id(reciter):
            errors.append(f"Invalid reciter_id: {reciter}")
            params.pop("reciter_id", None)

    elif action == "switch_theme":
        mode = params.get("mode")
        if mode not in ("light", "dark"):
            errors.append(f"Invalid mode: {mode}")
            params.pop("mode", None)

    elif action == "repeat_verse":
        count = params.get("count")
        if not isinstance(count, int) or count < 1 or count > 100:
            errors.append(f"Invalid count: {count}")
            params.pop("count", None)

    elif action == "bookmark_verse":
        surah = params.get("surah_number")
        verse = params.get("verse_number")
        if not isinstance(surah, int) or not validate_surah_number(surah):
            errors.append(f"Invalid surah_number: {surah}")
        elif not isinstance(verse, int) or not validate_verse_number(surah, verse):
            errors.append(f"Invalid verse_number {verse} for surah {surah}")

    valid = len(errors) == 0
    return valid, params, errors

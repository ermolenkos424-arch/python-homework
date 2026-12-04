"""Сортування каталогу: розкладає файли за категоріями.

Запуск:
    python sort.py /user/Desktop/Мотлох
"""

import re
import shutil
import sys
from pathlib import Path

# Категорії: назва каталогу -> розширення файлів (великими літерами, без крапки).
# Цей список можна доповнювати.
CATEGORIES = {
    "images": {"JPEG", "PNG", "JPG", "SVG"},
    "video": {"AVI", "MP4", "MOV", "MKV"},
    "documents": {"DOC", "DOCX", "TXT", "PDF", "XLSX", "PPTX"},
    "audio": {"MP3", "OGG", "WAV", "AMR"},
    "archives": {"ZIP", "GZ", "TAR"},
}

# Формат архіву для shutil.unpack_archive. Сама вона визначає формат за
# розширенням з урахуванням регістру, тому "ФОТО.ZIP" без підказки не розпакує.
ARCHIVE_FORMATS = {"ZIP": "zip", "TAR": "tar", "GZ": "gztar"}

# Транслітерація: кирилична літера -> латинські літери.
TRANSLIT = {
    "а": "a", "б": "b", "в": "v", "г": "h", "ґ": "g", "д": "d", "е": "e",
    "є": "ye", "ж": "zh", "з": "z", "и": "y", "і": "i", "ї": "yi", "й": "y",
    "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
    "с": "s", "т": "t", "у": "u", "ф": "f", "х": "kh", "ц": "ts", "ч": "ch",
    "ш": "sh", "щ": "shch", "ь": "", "ю": "yu", "я": "ya",
    "ё": "yo", "ъ": "", "ы": "y", "э": "e",
}

# Таблиця для str.translate: окремо малі й великі літери.
TRANS_TABLE = {}
for cyrillic, latin in TRANSLIT.items():
    TRANS_TABLE[ord(cyrillic)] = latin
    TRANS_TABLE[ord(cyrillic.upper())] = latin.upper()


def normalize(name: str) -> str:
    """Транслітерує кирилицю та замінює все, крім латинських літер і цифр, на '_'."""
    name = name.translate(TRANS_TABLE)
    return re.sub(r"[^A-Za-z0-9]", "_", name)


def unique_path(path: Path) -> Path:
    """Повертає вільний шлях: якщо path уже зайнятий, додає до імені _1, _2, ..."""
    result = path
    number = 1
    while result.exists():
        result = path.with_name(f"{path.stem}_{number}{path.suffix}")
        number += 1
    return result


def move_file(path: Path, target_dir: Path) -> None:
    """Переносить файл у target_dir під нормалізованим іменем. Розширення не змінюється."""
    target_dir.mkdir(exist_ok=True)
    new_path = unique_path(target_dir / (normalize(path.stem) + path.suffix))
    shutil.move(path, new_path)
    print(f"{path} -> {new_path}")


def handle_image(path: Path, root: Path) -> None:
    move_file(path, root / "images")


def handle_video(path: Path, root: Path) -> None:
    move_file(path, root / "video")


def handle_document(path: Path, root: Path) -> None:
    move_file(path, root / "documents")


def handle_audio(path: Path, root: Path) -> None:
    move_file(path, root / "audio")


def handle_other(path: Path, root: Path) -> None:
    move_file(path, root / "other")


def handle_archive(path: Path, root: Path) -> None:
    """Розпаковує архів у archives/<ім'я архіву без розширення>/."""
    name = path.stem
    if name.lower().endswith(".tar"):  # "ім'я.tar.gz" -> "ім'я"
        name = name[:-4]

    archives_dir = root / "archives"
    archives_dir.mkdir(exist_ok=True)
    target_dir = unique_path(archives_dir / normalize(name))
    target_dir.mkdir()

    archive_format = ARCHIVE_FORMATS.get(path.suffix[1:].upper())
    try:
        shutil.unpack_archive(path, target_dir, archive_format)
        print(f"{path} -> {target_dir} (розпаковано)")
    except Exception as error:
        # Розпакувати не вдалося: пошкоджений архів, пароль, звичайний .gz без tar.
        print(f"Не вдалося розпакувати {path}: {error}")
        shutil.rmtree(target_dir, ignore_errors=True)

    # Сам архів не видаляємо, а теж переносимо в archives.
    move_file(path, archives_dir)


# Яка функція обробляє яку категорію.
HANDLERS = {
    "images": handle_image,
    "video": handle_video,
    "documents": handle_document,
    "audio": handle_audio,
    "archives": handle_archive,
    "other": handle_other,
}


def get_category(path: Path) -> str:
    """Визначає категорію файла за розширенням (регістр розширення не важливий)."""
    extension = path.suffix[1:].upper()
    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category
    return "other"


def process_folder(folder: Path, root: Path) -> None:
    """Обробляє каталог: файли сортує, а для вкладених каталогів викликає сама себе."""
    for item in sorted(folder.iterdir()):
        if item.is_symlink():
            continue  # посилання не чіпаємо
        if item.is_dir():
            if folder == root and item.name.lower() in HANDLERS:
                continue  # каталоги з уже відсортованими файлами пропускаємо
            process_folder(item, root)  # рекурсія
            if not any(item.iterdir()):
                item.rmdir()  # після сортування каталог спорожнів
        else:
            handler = HANDLERS[get_category(item)]
            handler(item, root)


def main() -> None:
    if len(sys.argv) != 2:
        print('Запуск: python sort.py "шлях до каталогу"')
        sys.exit(1)

    root = Path(sys.argv[1])
    if not root.is_dir():
        print(f"Каталог не знайдено: {root}")
        sys.exit(1)

    process_folder(root, root)
    print("Готово.")


if __name__ == "__main__":
    main()
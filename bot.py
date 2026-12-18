"""Консольний бот-помічник: зберігає контакти (ім'я -> номер телефону).

Запуск:
    python bot.py
"""

from functools import wraps

contacts = {}  # ім'я -> номер телефону

EXIT_COMMANDS = ("good bye", "close", "exit")


def input_error(func):
    """Декоратор: перетворює помилку введення користувача на відповідь-підказку."""
    @wraps(func)
    def wrapper(*args):
        try:
            return func(*args)
        except KeyError:
            return "Contact not found"
        except ValueError:
            return "Give me name and phone please"
        except IndexError:
            return "Enter user name"
    return wrapper


def hello(*args) -> str:
    return "How can I help you?"


@input_error
def add_contact(*args) -> str:
    name, phone = args  # ValueError, якщо слів не рівно два
    contacts[name] = phone
    return "Contact added"


@input_error
def change_contact(*args) -> str:
    name, phone = args  # ValueError, якщо слів не рівно два
    if name not in contacts:
        raise KeyError(name)
    contacts[name] = phone
    return "Contact changed"


@input_error
def show_phone(*args) -> str:
    name = args[0]  # IndexError, якщо імені немає
    return contacts[name]  # KeyError, якщо такого контакту немає


def show_all(*args) -> str:
    if not contacts:
        return "No contacts saved"
    return "\n".join(f"{name}: {phone}" for name, phone in contacts.items())


def unknown_command(*args) -> str:
    return "Unknown command"


# Яка функція виконує яку команду.
HANDLERS = {
    "hello": hello,
    "add": add_contact,
    "change": change_contact,
    "phone": show_phone,
    "show all": show_all,
}


def parse_input(user_input: str) -> tuple:
    """Парсер команд: повертає назву команди та список її аргументів."""
    text = " ".join(user_input.split())  # прибираємо зайві пробіли
    lowered = text.lower()  # команди не чутливі до регістру
    for command in list(HANDLERS) + list(EXIT_COMMANDS):
        if lowered == command or lowered.startswith(command + " "):
            return command, text[len(command):].split()
    return "", []


def main() -> None:
    """Цикл запит-відповідь. Усі input і print - тільки тут."""
    while True:
        command, args = parse_input(input("> "))
        if command in EXIT_COMMANDS:
            print("Good bye!")
            break
        handler = HANDLERS.get(command, unknown_command)
        print(handler(*args))


if __name__ == "__main__":
    main()
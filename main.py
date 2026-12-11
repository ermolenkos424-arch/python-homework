"""Дні народження колег на тиждень вперед.

Запуск:
    python main.py
"""

from datetime import date, datetime

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]


def birthday_in_year(birthday: date, year: int) -> date:
    """Повертає день народження у вказаному році (29 лютого -> 1 березня, якщо рік невисокосний)."""
    try:
        return birthday.replace(year=year)
    except ValueError:
        return birthday.replace(year=year, month=3, day=1)


def get_birthdays_per_week(users: list) -> dict:
    """Повертає словник {день тижня: [імена]} з днями народження на 7 днів від сьогодні."""
    today = date.today()
    result = {}

    for user in users:
        birthday = birthday_in_year(user["birthday"], today.year)
        if birthday < today:  # цього року вже минув - беремо наступний рік
            birthday = birthday_in_year(user["birthday"], today.year + 1)

        if (birthday - today).days >= 7:
            continue  # не в найближчі 7 днів

        weekday = birthday.weekday()  # 0 - понеділок, 6 - неділя
        if weekday < 5:
            day_name = WEEKDAYS[weekday]
        else:
            day_name = "Monday"  # вихідні переносимо на понеділок
        result.setdefault(day_name, []).append(user["name"])

    return result


if __name__ == "__main__":
    # Тестовий список. Імена й дати вигадані: справжні імена та дати народження -
    # це персональні дані, тому в публічному репозиторії їх немає.
    users = [
        {"name": "Ivan Petrenko", "birthday": datetime(1990, 12, 14).date()},
        {"name": "Olena Kovalenko", "birthday": datetime(1985, 12, 16).date()},
        {"name": "Mykola Bondar", "birthday": datetime(1993, 6, 5).date()},
    ]

    result = get_birthdays_per_week(users)
    print(result)
    for day_name, names in result.items():
        print(f"{day_name}: {', '.join(names)}")

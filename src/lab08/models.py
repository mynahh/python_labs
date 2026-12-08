"""Модель студента в виде словаря."""

import re
from datetime import date

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def make_student(fio, birthdate, group, gpa) -> dict:
    """Создаёт проверенную запись и приводит GPA к float."""
    rec = {"fio": fio, "birthdate": birthdate, "group": group, "gpa": gpa}
    validate_student(rec)
    rec["gpa"] = float(gpa)
    return rec


def validate_student(rec: dict) -> None:
    """Проверяет структуру и значения записи, не меняя её."""
    if not isinstance(rec, dict):
        raise ValueError("запись Student должна быть словарём")
    if set(rec) != set(STUDENT_FIELDS):
        missing = [key for key in STUDENT_FIELDS if key not in rec]
        extra = [key for key in rec if key not in STUDENT_FIELDS]
        raise ValueError(f"неверные поля Student: отсутствуют {missing}, лишние {extra}")

    for field in ("fio", "group"):
        value = rec[field]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} должен быть непустой строкой")

    birthdate = rec["birthdate"]
    if not isinstance(birthdate, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}", birthdate
    ):
        raise ValueError("birthdate должен быть строкой в формате YYYY-MM-DD")
    try:
        birthday = date.fromisoformat(birthdate)
    except ValueError as exc:
        raise ValueError(f"birthdate: даты {birthdate} не существует") from exc
    if birthday > date.today():
        raise ValueError("birthdate не может быть в будущем")

    gpa = rec["gpa"]
    if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
        raise ValueError("gpa должен быть числом (int или float)")
    if not 0 <= gpa <= 5:
        raise ValueError(f"gpa должен быть от 0 до 5, получено {gpa}")


def student_age(rec: dict, today=None) -> int:
    """Возвращает число полных лет на указанную дату."""
    validate_student(rec)
    birthday = date.fromisoformat(rec["birthdate"])
    if today is None:
        today = date.today()
    age = today.year - birthday.year
    if (today.month, today.day) < (birthday.month, birthday.day):
        age -= 1
    return age


def format_student(rec: dict) -> str:
    """Возвращает строку с фамилией, инициалами, группой, возрастом и GPA."""
    age = student_age(rec)
    surname, *names = rec["fio"].split()
    initials = "".join(f"{name[0].upper()}." for name in names)
    short_fio = f"{surname} {initials}" if initials else surname

    if 11 <= age % 100 <= 14:
        years = "лет"
    elif age % 10 == 1:
        years = "год"
    elif age % 10 in (2, 3, 4):
        years = "года"
    else:
        years = "лет"
    return f"{short_fio} ({rec['group']}), {age} {years}, GPA {rec['gpa']:.2f}"


def student_to_dict(rec: dict) -> dict:
    """Проверяет запись и возвращает её копию."""
    validate_student(rec)
    return rec.copy()


def student_from_dict(d: dict) -> dict:
    """Собирает запись из четырёх обязательных полей входного словаря."""
    if not isinstance(d, dict):
        raise ValueError("запись Student должна быть словарём")
    missing = [key for key in STUDENT_FIELDS if key not in d]
    if missing:
        raise ValueError(f"отсутствуют обязательные поля Student: {missing}")
    return make_student(**{key: d[key] for key in STUDENT_FIELDS})

if __name__ == "__main__":
    student = make_student(
        "Иванов Иван Иванович ", "2007-09-20", "БИВТ-25-4-4", 4.3
    )

    print("=== Карточка студента ===")
    print(format_student(student))

    print("\n=== Проверка GPA = 7 ===")
    try:
        make_student(student["fio"], student["birthdate"], student["group"], 7)
    except ValueError as error:
        print(f"ValueError: {error}")
#python3 -m src.lab08.models

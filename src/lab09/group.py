"""Хранение записей Student в CSV и операции CRUD."""

import csv
from pathlib import Path
from tempfile import NamedTemporaryFile

from src.lab08.models import STUDENT_FIELDS, student_from_dict, validate_student


def ensure_storage(path) -> None:
    """Создаёт CSV с заголовком и недостающие каталоги."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf-8", newline="") as file:
            csv.DictWriter(file, fieldnames=STUDENT_FIELDS).writeheader()
    except FileExistsError:
        if not path.is_file():
            raise


def load_students(path) -> list[dict]:
    """Читает и проверяет все записи. Для отсутствующего файла возвращает []."""
    path = Path(path)
    try:
        file = path.open(encoding="utf-8", newline="")
    except FileNotFoundError:
        return []

    with file:
        reader = csv.DictReader(file, strict=True)
        try:
            if reader.fieldnames != list(STUDENT_FIELDS):
                expected = ",".join(STUDENT_FIELDS)
                raise ValueError(f"ожидался заголовок CSV: {expected}")

            students = []
            for row in reader:
                try:
                    if None in row:
                        raise ValueError("лишние столбцы")
                    if None in row.values():
                        raise ValueError("не хватает столбцов")
                    try:
                        row["gpa"] = float(row["gpa"])
                    except ValueError as exc:
                        raise ValueError("gpa должен быть числом") from exc
                    students.append(student_from_dict(row))
                except ValueError as exc:
                    raise ValueError(f"строка CSV {reader.line_num}: {exc}") from exc
        except csv.Error as exc:
            raise ValueError(f"некорректный CSV около строки {reader.line_num}: {exc}") from exc
    return students


def save_students(path, students) -> None:
    """Записывает все записи и заменяет исходный файл после успешной записи."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        mode="w", dir=path.parent, encoding="utf-8", newline="", delete=False
    ) as file:
        temporary_path = Path(file.name)
        try:
            writer = csv.DictWriter(file, fieldnames=STUDENT_FIELDS)
            writer.writeheader()
            writer.writerows(students)
            file.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)


def add_student(path, student: dict) -> None:
    """Проверяет запись и добавляет её в конец списка."""
    validate_student(student)
    students = load_students(path)
    students.append(student)
    save_students(path, students)


def list_students(path, sort_by=None) -> list[dict]:
    """Возвращает записи в порядке файла или сортирует по возрастанию."""
    if sort_by not in (None, "fio", "gpa"):
        raise ValueError("sort_by должен быть fio, gpa или None")
    students = load_students(path)
    if sort_by is None:
        return students
    return sorted(students, key=lambda student: student[sort_by])


def find_students(path, substr: str) -> list[dict]:
    """Находит студентов по подстроке ФИО без учёта регистра."""
    query = substr.casefold()
    return [s for s in load_students(path) if query in s["fio"].casefold()]


def remove_student(path, fio: str) -> int:
    """Удаляет все записи с указанным ФИО и возвращает их количество."""
    students = load_students(path)
    remaining = [s for s in students if s["fio"] != fio]
    removed = len(students) - len(remaining)
    if removed:
        save_students(path, remaining)
    return removed


def update_student(path, fio: str, **fields) -> bool:
    """Проверяет и сохраняет изменения в первой записи с указанным ФИО."""
    for field in fields:
        if field not in STUDENT_FIELDS:
            raise KeyError(f"неизвестное поле Student: {field}")

    students = load_students(path)
    for index, student in enumerate(students):
        if student["fio"] == fio:
            updated = {**student, **fields}
            validate_student(updated)
            students[index] = updated
            save_students(path, students)
            return True
    return False

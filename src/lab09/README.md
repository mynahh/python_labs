# Лабораторная работа № 9. База данных на CSV

## Цель работы

Реализовать хранилище записей Student на основе CSV, выполнить операции CRUD и управлять записями из командной строки.

## Структура записи Student

CSV хранится в UTF-8. Заголовок содержит четыре поля в порядке, заданном константой `STUDENT_FIELDS` из ЛР8.

| Поле | Тип в записи Python | Правило |
| --- | --- | --- |
| `fio` | `str` | Непустое ФИО. |
| `birthdate` | `str` | Существующая дата в формате `YYYY-MM-DD`, не позже сегодняшнего дня. |
| `group` | `str` | Непустое название группы. |
| `gpa` | `float` | Средний балл от 0 до 5 включительно. |

## Функции

| Функция | Что делает |
| --- | --- |
| `ensure_storage(path)` | Создаёт недостающие каталоги и CSV с заголовком. |
| `load_students(path)` | Проверяет заголовок и строки. Для отсутствующего файла возвращает пустой список. |
| `save_students(path, students)` | Записывает заголовок и весь список, затем заменяет CSV готовым файлом. |
| `add_student(path, student)` | Проверяет запись и добавляет её в конец файла. |
| `list_students(path, sort_by=None)` | Возвращает записи в порядке файла или сортирует по возрастанию ФИО либо GPA. |
| `find_students(path, substr)` | Ищет подстроку в ФИО без учёта регистра. |
| `update_student(path, fio, **fields)` | Обновляет первую запись с точным совпадением ФИО. Возвращает `True`, если запись найдена, иначе `False`. |
| `remove_student(path, fio)` | Удаляет все записи с точным совпадением ФИО и возвращает их количество. |
## Код
### group.py
``` python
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
```
### cli_students.py
```python
"""Команды для работы с CSV-хранилищем студентов."""

import argparse
import sys
from pathlib import Path

from src.lab08.models import format_student
from src.lab09.group import add_student,find_students,list_students,remove_student,update_student

DEFAULT_DB = Path("data/lab09/students.csv")

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="CSV-хранилище студентов")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="путь к CSV")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="добавить студента")
    add.add_argument("--fio", required=True)
    add.add_argument("--birthdate", required=True)
    add.add_argument("--group", required=True)
    add.add_argument("--gpa", required=True)

    listing = commands.add_parser("list", help="показать студентов")
    listing.add_argument("--sort", choices=("fio", "gpa"))

    find = commands.add_parser("find", help="найти по подстроке ФИО")
    find.add_argument("--q", required=True)

    remove = commands.add_parser("remove", help="удалить записи по ФИО")
    remove.add_argument("--fio", required=True)

    update = commands.add_parser("update", help="обновить первую запись по ФИО")
    update.add_argument("--fio", required=True)
    update.add_argument("--gpa")
    update.add_argument("--group")
    update.add_argument("--birthdate")

    for command in (add, listing, find, remove, update):
        command.add_argument(
            "--db", type=Path, default=argparse.SUPPRESS, help="путь к CSV"
        )
    return parser


def parse_gpa(value: str) -> float:
    try:
        return float(value)
    except ValueError as exc:
        raise ValueError("gpa должен быть числом, например 4.3") from exc


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "add":
            student = {"fio": args.fio,"birthdate": args.birthdate,"group": args.group,"gpa": parse_gpa(args.gpa)}
            add_student(args.db, student)
            print(f"Добавлен студент: {args.fio}")
        elif args.command == "list":
            for student in list_students(args.db, sort_by=args.sort):
                print(format_student(student))
        elif args.command == "find":
            for student in find_students(args.db, args.q):
                print(format_student(student))
        elif args.command == "remove":
            count = remove_student(args.db, args.fio)
            print(f"Удалено записей: {count}")
        elif args.command == "update":
            fields = {}
            if args.gpa is not None:
                fields["gpa"] = parse_gpa(args.gpa)
            if args.group is not None:
                fields["group"] = args.group
            if args.birthdate is not None:
                fields["birthdate"] = args.birthdate
            if not fields:
                raise ValueError("укажите хотя бы одно поле для обновления")
            if update_student(args.db, args.fio, **fields):
                print(f"Обновлена запись: {args.fio}")
            else:
                print(f"Студент не найден: {args.fio}")
    except (ValueError, KeyError, OSError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
```
## Примеры запуска

Команды запускаются из корня репозитория. По умолчанию CLI использует `data/lab09/students.csv`. Через `--db` можно указать другой CSV, например `python3 -m src.lab09.cli_students --db demo.csv list`.

Перед демонстрацией в CSV была одна строка с Ивановым Иваном и GPA 4.3. Возраст в выводе зависит от даты запуска.


python3 -m src.lab09.cli_students add --fio "Петрова Анна" --birthdate 2007-09-20 --group БИВТ-26-6-2 --gpa 3.8
![](/images/lab09/ add.png)
python3 -m src.lab09.cli_students list
![](/images/lab09/list.png)
python3 -m src.lab09.cli_students list --sort gpa
![](/images/lab09/sort.png)
python3 -m src.lab09.cli_students find --q "ПЕТРОВ"
![](/images/lab09/FIND.png)
python3 -m src.lab09.cli_students update --fio "Иванов Иван" --gpa 4.9
![](/images/lab09/update.png)
python3 -m src.lab09.cli_students remove --fio "Петрова Анна"
![](/images/lab09/remove.png)






```




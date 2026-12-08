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

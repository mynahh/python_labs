
import json

from .models import student_from_dict, student_to_dict


def students_to_json(students: list[dict], path) -> None:
    """Проверяет все записи и сохраняет их в JSON-файл в UTF-8."""
    data = [student_to_dict(student) for student in students]
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def students_from_json(path) -> list[dict]:
    """Читает JSON-массив и сообщает номер первой ошибочной записи."""
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError("в JSON ожидался массив записей Student")

    students = []
    for number, item in enumerate(data, start=1):
        try:
            students.append(student_from_dict(item))
        except ValueError as exc:
            raise ValueError(f"Запись {number}: {exc}") from exc
    return students


if __name__ == "__main__":
    from pathlib import Path

    input_path = Path("data/samples/lab08/students_input.json")
    output_path = Path("data/out/lab08/students_output.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    students = students_from_json(input_path)
    students_to_json=(students, output_path)
    restored = students_from_json(output_path)

    print(restored)
    print("Записи совпали:", students == restored)
# python3 -m src.lab08.serialize

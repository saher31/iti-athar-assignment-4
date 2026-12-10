import csv
from decimal import Decimal
from pathlib import Path


def read_config(path):
    with path.open(newline="") as config_file:
        return [
            {
                "column": row["column_name"],
                "max_score": Decimal(row["max_score"]),
                "weight_percent": Decimal(row["weight_percent"]),
            }
            for row in csv.DictReader(config_file)
        ]


def read_students(path):
    with path.open(newline="") as students_file:
        reader = csv.DictReader(students_file)
        if reader.fieldnames is None:
            raise ValueError(f"{path} is missing a CSV header")
        return reader.fieldnames, list(reader)


def get_grade(student, column):
    value = student.get(column, "")
    return Decimal(value) if value not in (None, "") else Decimal(0)


def format_grade(grade):
    return f"{grade:.2f}"


def calculate_grade(student, config):
    quiz_best = max(get_grade(student, "quiz"), get_grade(student, "quiz2"))
    student["quiz_best"] = format_grade(quiz_best)

    weighted_total = Decimal(0)
    for item in config:
        if item["max_score"] == 0:
            raise ValueError(f"max_score for {item['column']!r} cannot be zero")

        weighted_total += (
            get_grade(student, item["column"])
            / item["max_score"]
            * item["weight_percent"]
        )

    bonus = get_grade(student, "Bonus")
    student["Final Grade"] = format_grade(weighted_total / 10 + bonus)

    required_columns_missing = any(
        student.get(column, "") in (None, "")
        for column in ("Assignment1", "Assignment2")
    )
    both_quizzes_missing = (
        student.get("quiz", "") in (None, "")
        and student.get("quiz2", "") in (None, "")
    )
    student["Missing Data"] = required_columns_missing or both_quizzes_missing


def main():
    base_dir = Path(__file__).resolve().parent
    config = read_config(base_dir / "config.csv")
    fieldnames, students = read_students(base_dir / "students.csv")

    for student in students:
        calculate_grade(student, config)

    output_fields = list(fieldnames)
    for column in ("quiz_best", "Final Grade", "Missing Data"):
        if column not in output_fields:
            output_fields.append(column)

    with (base_dir / "output.csv").open("w", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=output_fields)
        writer.writeheader()
        writer.writerows(students)


if __name__ == "__main__":
    main()

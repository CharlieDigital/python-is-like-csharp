# Demonstrates: Range logic belongs in if/elif, not match
# Guide: docs/pages/basics/conditionals.md#switch-expressions
# Run:   uv run python src/python/scripts/basics/conditionals/grade_function.py
from typing import Literal, assert_never

type Grade = Literal["A+", "A", "B", "C"]


def course_grade(coursework: int, midterm: int, finals: int) -> Grade:
    if coursework > 90 and midterm > 90 and finals > 95:
        return "A+"
    if coursework > 80 and midterm > 90 and finals > 90:
        return "A"
    if coursework > 80 and midterm > 80 and finals > 80:
        return "B"
    return "C"


def points(grade: Grade) -> int:
    match grade:
        case "A+" | "A":
            return 4
        case "B":
            return 3
        case "C":
            return 2
        case _:
            assert_never(grade)  # ty reports a missing case


print(course_grade(87, 91, 98))
print(points(course_grade(87, 91, 98)))

# A dict lookup is the other idiomatic "switch expression"
bonus = {"A+": 10, "A": 5}
print(bonus.get(course_grade(95, 95, 99), 0))

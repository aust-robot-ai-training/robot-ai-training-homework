"""Pure calculation logic for the GPA calculator."""

from dataclasses import dataclass
from math import isfinite
from typing import Iterable


@dataclass(frozen=True)
class Course:
    name: str
    credit: float
    score: float

    def __post_init__(self) -> None:
        name = self.name.strip()
        if not name:
            raise ValueError("课程名称不能为空")
        if not isfinite(float(self.credit)) or float(self.credit) <= 0:
            raise ValueError("学分必须是正数")
        if not isfinite(float(self.score)) or not 0 <= float(self.score) <= 100:
            raise ValueError("成绩必须在 0 到 100 之间")
        object.__setattr__(self, "name", name)
        object.__setattr__(self, "credit", float(self.credit))
        object.__setattr__(self, "score", float(self.score))

    @property
    def grade_point(self) -> float:
        return score_to_grade_point(self.score)


def score_to_grade_point(score: float) -> float:
    score = float(score)
    if not isfinite(score) or not 0 <= score <= 100:
        raise ValueError("成绩必须在 0 到 100 之间")
    if score >= 90:
        return 4.0
    if score >= 80:
        return 3.0
    if score >= 70:
        return 2.0
    if score >= 60:
        return 1.0
    return 0.0


def calculate_summary(courses: Iterable[Course]) -> dict[str, float]:
    course_list = list(courses)
    total_credit = sum(course.credit for course in course_list)
    if total_credit == 0:
        return {
            "total_credits": 0.0,
            "weighted_average": 0.0,
            "gpa": 0.0,
        }

    weighted_average = sum(
        course.credit * course.score for course in course_list
    ) / total_credit
    gpa = sum(
        course.credit * course.grade_point for course in course_list
    ) / total_credit
    return {
        "total_credits": round(total_credit, 2),
        "weighted_average": round(weighted_average, 2),
        "gpa": round(gpa, 2),
    }

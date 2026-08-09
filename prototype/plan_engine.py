"""FitMate plan engine prototype (deterministic core).

Pure functions only: profile + daily condition in, today's targets and session out.
The conversational agent layer explains these numbers — it never invents them.
"""

from __future__ import annotations

from dataclasses import dataclass

ACTIVITY_FACTORS = {"sedentary": 1.2, "light": 1.375, "moderate": 1.55, "high": 1.725}
GOAL_KCAL_OFFSET = {"cut": -400, "maintain": 0, "bulk": +300}
GOAL_PROTEIN_PER_KG = {"cut": 2.0, "maintain": 1.6, "bulk": 1.8}
SPLIT_ROTATION = ("push", "pull", "legs")

SESSION_TEMPLATES = {
    "push": ("bench press", "overhead press", "incline dumbbell press", "triceps pushdown"),
    "pull": ("deadlift", "barbell row", "lat pulldown", "biceps curl"),
    "legs": ("squat", "leg press", "romanian deadlift", "calf raise"),
}

DELOAD_THRESHOLD = 0.4  # condition below this -> recovery session
MIN_PER_EXERCISE = 12   # minutes budgeted per exercise incl. rest


@dataclass(frozen=True)
class Profile:
    weight_kg: float
    height_cm: float
    age: int
    sex: str  # "male" | "female"
    goal: str  # "cut" | "maintain" | "bulk"
    activity: str = "light"


@dataclass(frozen=True)
class DailyCondition:
    sleep_score: float  # 0..1
    soreness: float     # 0 (none) .. 1 (severe)
    motivation: float   # 0..1
    available_min: int


@dataclass(frozen=True)
class DayPlan:
    kcal_target: int
    protein_g: int
    split: str
    exercises: tuple[str, ...]
    sets_per_exercise: int
    deload: bool
    rationale: str


def bmr_mifflin_st_jeor(profile: Profile) -> float:
    base = 10 * profile.weight_kg + 6.25 * profile.height_cm - 5 * profile.age
    return base + (5 if profile.sex == "male" else -161)


def kcal_target(profile: Profile) -> int:
    tdee = bmr_mifflin_st_jeor(profile) * ACTIVITY_FACTORS[profile.activity]
    return round(tdee + GOAL_KCAL_OFFSET[profile.goal])


def protein_target_g(profile: Profile) -> int:
    return round(profile.weight_kg * GOAL_PROTEIN_PER_KG[profile.goal])


def condition_score(condition: DailyCondition) -> float:
    """Weighted readiness in [0, 1]: sleep matters most, then soreness."""
    score = (
        0.45 * condition.sleep_score
        + 0.35 * (1 - condition.soreness)
        + 0.20 * condition.motivation
    )
    return max(0.0, min(1.0, score))


def build_day_plan(
    profile: Profile, condition: DailyCondition, day_index: int
) -> DayPlan:
    split = SPLIT_ROTATION[day_index % len(SPLIT_ROTATION)]
    readiness = condition_score(condition)

    if readiness < DELOAD_THRESHOLD:
        exercises = SESSION_TEMPLATES[split][:2]
        return DayPlan(
            kcal_target=kcal_target(profile),
            protein_g=protein_target_g(profile),
            split=split,
            exercises=exercises,
            sets_per_exercise=2,
            deload=True,
            rationale=(
                f"Readiness {readiness:.2f} < {DELOAD_THRESHOLD}: recovery day. "
                "Light technique work only; protein target unchanged."
            ),
        )

    max_by_time = max(1, condition.available_min // MIN_PER_EXERCISE)
    exercises = SESSION_TEMPLATES[split][: min(4, max_by_time)]
    sets = 3 if readiness < 0.75 else 4
    return DayPlan(
        kcal_target=kcal_target(profile),
        protein_g=protein_target_g(profile),
        split=split,
        exercises=exercises,
        sets_per_exercise=sets,
        deload=False,
        rationale=(
            f"Readiness {readiness:.2f}: {sets} sets x {len(exercises)} exercises "
            f"({split}), fitted to {condition.available_min} min."
        ),
    )


def _demo() -> None:
    me = Profile(weight_kg=63, height_cm=172, age=21, sex="male", goal="bulk")
    good_day = DailyCondition(sleep_score=0.9, soreness=0.1, motivation=0.8, available_min=60)
    bad_day = DailyCondition(sleep_score=0.3, soreness=0.8, motivation=0.4, available_min=30)
    for label, condition in (("good day", good_day), ("bad day", bad_day)):
        plan = build_day_plan(me, condition, day_index=0)
        print(f"--- {label} ---")
        print(f"kcal {plan.kcal_target} / protein {plan.protein_g} g / {plan.split}")
        print(f"{plan.sets_per_exercise} sets x {plan.exercises}")
        print(plan.rationale)


if __name__ == "__main__":
    _demo()

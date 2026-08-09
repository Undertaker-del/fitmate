from plan_engine import (
    DELOAD_THRESHOLD,
    DailyCondition,
    Profile,
    build_day_plan,
    condition_score,
    kcal_target,
    protein_target_g,
)

BULKING_MALE = Profile(weight_kg=63, height_cm=172, age=21, sex="male", goal="bulk")
CUTTING_FEMALE = Profile(
    weight_kg=55, height_cm=160, age=30, sex="female", goal="cut", activity="moderate"
)
GOOD_DAY = DailyCondition(sleep_score=0.9, soreness=0.1, motivation=0.8, available_min=60)
BAD_DAY = DailyCondition(sleep_score=0.2, soreness=0.9, motivation=0.3, available_min=60)


def test_kcal_targets_are_physiologically_sane():
    assert 2300 <= kcal_target(BULKING_MALE) <= 3200
    assert 1300 <= kcal_target(CUTTING_FEMALE) <= 2000


def test_bulk_eats_more_than_cut_for_same_body():
    cut = Profile(weight_kg=63, height_cm=172, age=21, sex="male", goal="cut")
    assert kcal_target(BULKING_MALE) - kcal_target(cut) == 700


def test_protein_scales_with_goal():
    assert protein_target_g(CUTTING_FEMALE) == 110  # 2.0 g/kg on a cut
    assert protein_target_g(BULKING_MALE) == round(63 * 1.8)


def test_condition_score_bounded():
    assert 0.0 <= condition_score(BAD_DAY) < DELOAD_THRESHOLD
    assert condition_score(GOOD_DAY) > 0.8


def test_bad_day_triggers_deload():
    plan = build_day_plan(BULKING_MALE, BAD_DAY, day_index=0)
    assert plan.deload
    assert plan.sets_per_exercise == 2
    assert len(plan.exercises) == 2


def test_good_day_gets_full_session():
    plan = build_day_plan(BULKING_MALE, GOOD_DAY, day_index=0)
    assert not plan.deload
    assert plan.sets_per_exercise == 4
    assert len(plan.exercises) == 4


def test_short_time_budget_caps_exercises():
    rushed = DailyCondition(sleep_score=0.9, soreness=0.1, motivation=0.8, available_min=25)
    plan = build_day_plan(BULKING_MALE, rushed, day_index=0)
    assert len(plan.exercises) == 2


def test_split_rotates_by_day():
    splits = [
        build_day_plan(BULKING_MALE, GOOD_DAY, day_index=i).split for i in range(3)
    ]
    assert splits == ["push", "pull", "legs"]

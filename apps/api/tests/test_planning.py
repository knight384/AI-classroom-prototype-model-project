from collections import Counter
from datetime import date

from classroom.storage.exam_goals import ExamGoalBody
from classroom.storage.planning import TopicEvidence, plan


def test_plan_preserves_workload_deadline_and_task_order():
    today = date(2026, 12, 7)
    goal = ExamGoalBody(
        title="Physics overview",
        exam_date=date(2026, 12, 12),
        timezone="UTC",
        topics=("ohms-law", "electric-power"),
        study_days=(0, 2, 4),
        daily_minutes=35,
        priority_topics=("electric-power",),
    )
    evidence = {
        "ohms-law": TopicEvidence(False, False, 0),
        "electric-power": TopicEvidence(True, True, 1),
    }
    due = Counter({today: 5, date(2026, 12, 8): 2})
    result = plan(goal, 1, today, evidence, due)
    assert result == plan(goal, 1, today, evidence, due)
    assert result.available_minutes == 105
    assert not result.unscheduled
    assert all(
        day.day.weekday() in goal.study_days and day.day < goal.exam_date for day in result.days
    )
    assert all(sum(activity.minutes for activity in day.activities) <= 35 for day in result.days)
    assert [(activity.kind, activity.topic) for activity in result.days[0].activities] == [
        ("flashcards", None),
        ("remedial", "electric-power"),
    ]
    assert sum(a.cards or 0 for day in result.days for a in day.activities) == 7
    assert result.scheduled_minutes == 79


def test_infeasible_plan_reports_unallocated_work_and_keeps_prerequisite_order():
    today = date(2026, 12, 7)
    goal = ExamGoalBody(
        title="Tomorrow",
        exam_date=date(2026, 12, 8),
        timezone="UTC",
        topics=("ohms-law",),
        daily_minutes=15,
        study_days=(0,),
    )
    result = plan(goal, 2, today, {"ohms-law": TopicEvidence(False, False, 0)}, Counter())
    assert result.goal_revision == 2
    assert result.scheduled_minutes == result.available_minutes == 15
    assert [task.kind for task in result.days[0].activities] == ["lesson"]
    assert [task.kind for task in result.unscheduled] == ["practice", "final_review"]


def test_missed_checklist_respects_capacity_and_task_order():
    from uuid import UUID

    from classroom.storage.checklists import ChecklistTask, fits, move_missed
    from classroom.storage.planning import PlannedActivity

    today = date(2026, 12, 7)
    missed_day = date(2026, 12, 4)
    goal = ExamGoalBody(
        title="Practice exam",
        exam_date=date(2026, 12, 10),
        timezone="UTC",
        topics=("ohms-law",),
        daily_minutes=15,
        study_days=(0, 2),
    )
    lesson = ChecklistTask(
        id=UUID(int=1),
        activity=PlannedActivity(kind="lesson", minutes=15, topic="ohms-law"),
        day=missed_day,
        earliest=missed_day,
    )
    practice = ChecklistTask(
        id=UUID(int=2),
        activity=PlannedActivity(kind="practice", minutes=15, topic="ohms-law"),
        day=missed_day,
        earliest=missed_day,
    )
    final = ChecklistTask(
        id=UUID(int=3),
        activity=PlannedActivity(kind="final_review", minutes=10, topic="ohms-law"),
        day=None,
        earliest=missed_day,
    )
    moved = move_missed([lesson, practice, final], goal, today)
    assert [task.day for task in moved] == [today, date(2026, 12, 9), None]
    assert not fits(moved[2], moved, today, goal)
    assert not fits(moved[0], moved, goal.exam_date, goal)
    assert moved == move_missed(moved, goal, today)

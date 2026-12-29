import pytest

from services.user_progress import UserProgressService
from repos.database import UserProgressRepo, ContentRepo


@pytest.mark.parametrize(
    "answer, expected",
    [
        ("one two three four five", False),  # exactly 5 words -> must be > 5
        ("one two three four five six", True),  # 6 words -> ok
        ("repeat repeat repeat alpha beta gamma delta", True),  # repeated 3 times -> ok
        ("Repeat repeat REPEAT repeat alpha beta gamma", False),  # repeated 4 times, case-insensitive -> reject
        ("абракадабра   с пробелами  и табуляцией\nэто проверка", True),
    ],
)
def test_is_valid_answer_rules(answer, expected):
    assert UserProgressService.is_valid_answer(answer, task="Совсем другой вопрос") is expected


@pytest.mark.parametrize(
    "answer, task",
    [
        ("Что такое Linux?", "Что такое Linux?"),
        ("  ЧТО   такое  linux. ", "Что такое Linux?"),
        ("Что такое цифровая гигиена и для чего она нужна?", "Что такое цифровая гигиена и для чего она нужна?"),
    ],
)
def test_is_valid_answer_rejects_question_itself(answer, task):
    assert UserProgressService.is_valid_answer(answer, task=task) is False


@pytest.mark.parametrize(
    "bad_answer",
    [
        "слишком короткий ответ совсем",
        "spam spam spam spam alpha beta gamma",
        "Какой-то вопрос",
    ],
)
async def test_check_solution_rejected_before_classifier_without_side_effects(seeded_session, monkeypatch, bad_answer):
    svc = UserProgressService(upr=UserProgressRepo(seeded_session), cr=ContentRepo(seeded_session))
    await svc.unlock_first_levels(user_id=1)

    calls = []
    monkeypatch.setattr("services.user_progress.predict", lambda text: calls.append(text))

    resp = await svc.check_solution(user_id=1, level_id=1, user_answer=bad_answer)

    assert resp.correct_percentage == 0
    assert resp.is_correct is False
    assert calls == []
    assert await svc.upr.get_exp_points(1) == 50
    assert await svc.upr.get_status(1, 1) == "unlocked"
    assert await svc.upr.get_status(1, 2) is None

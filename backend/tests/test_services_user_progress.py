import pytest

from repos.database import UserProgressRepo, ContentRepo
from services.user_progress import UserProgressService, LevelDTO, BuyLevelDTO
from errors.custom_errors import LevelNotFound, LevelNotAvailable, NotEnoughExpPoints


@pytest.fixture
def service(seeded_session):
    return UserProgressService(upr=UserProgressRepo(seeded_session), cr=ContentRepo(seeded_session))


@pytest.fixture
def mock_predict(monkeypatch):
    def _set(payload):
        monkeypatch.setattr("services.user_progress.predict", lambda text: payload)
    return _set


# ---------------- analyze_model_predict ----------------

def test_analyze_model_predict_match_and_threshold():
    ok = UserProgressService.analyze_model_predict({"label": 3, "confidence": 0.95}, expected_label=3)
    assert ok.is_correct is True and ok.correct_percentage == 95

    boundary = UserProgressService.analyze_model_predict({"label": 3, "confidence": 0.09}, expected_label=3)
    assert boundary.is_correct is False

    mismatch = UserProgressService.analyze_model_predict({"label": 2, "confidence": 0.99}, expected_label=3)
    assert mismatch.is_correct is False


@pytest.mark.parametrize(
    "payload",
    [
        {"confidence": 0.5},
        {"label": 1},
        {"label": "1", "confidence": 0.5},
        {"label": 1, "confidence": 1},
    ],
)
def test_analyze_model_predict_invalid_documents(payload):
    with pytest.raises(ValueError):
        UserProgressService.analyze_model_predict(payload, expected_label=1)


# ---------------- get_level ----------------

async def test_get_level_dto_and_not_found(service):
    dto = await service.get_level(1)
    assert isinstance(dto, LevelDTO)
    assert (dto.id, dto.rid, dto.level_num, dto.cost, dto.reward) == (1, 1, 1, 10, 20)

    with pytest.raises(LevelNotFound):
        await service.get_level(9999)


# ---------------- unlock_first_levels ----------------

async def test_unlock_first_levels_commits(service):
    await service.unlock_first_levels(user_id=1)
    assert await service.upr.get_status(1, 1) == "unlocked"
    assert await service.upr.get_status(1, 4) == "unlocked"


# ---------------- check_solution ----------------

VALID_ANSWER = "this is a sufficiently detailed answer for test"


async def test_check_solution_correct_grants_reward_and_unlocks_next(service, mock_predict, session_factory):
    await service.unlock_first_levels(user_id=1)
    mock_predict({"label": 1, "confidence": 0.9})

    resp = await service.check_solution(user_id=1, level_id=1, user_answer=VALID_ANSWER)

    assert resp.is_correct is True and resp.correct_percentage == 90
    assert await service.upr.get_exp_points(1) == 50 + 20
    assert await service.upr.get_status(1, 1) == "passed"
    assert await service.upr.get_status(1, 2) == "unlocked"

    async with session_factory() as s:
        assert await UserProgressRepo(s).get_exp_points(1) == 70


async def test_check_solution_wrong_answer_no_side_effects(service, mock_predict):
    await service.unlock_first_levels(user_id=1)
    mock_predict({"label": 9, "confidence": 0.95})

    resp = await service.check_solution(user_id=1, level_id=1, user_answer=VALID_ANSWER)

    assert resp.is_correct is False
    assert await service.upr.get_exp_points(1) == 50
    assert await service.upr.get_status(1, 1) == "unlocked"
    assert await service.upr.get_status(1, 2) is None


async def test_check_solution_rejects_locked_and_already_passed(service, mock_predict):
    await service.unlock_first_levels(user_id=1)
    mock_predict({"label": 2, "confidence": 0.9})

    with pytest.raises(LevelNotAvailable):
        await service.check_solution(user_id=1, level_id=2, user_answer=VALID_ANSWER)

    mock_predict({"label": 1, "confidence": 0.9})
    await service.check_solution(user_id=1, level_id=1, user_answer=VALID_ANSWER)

    mock_predict({"label": 1, "confidence": 0.99})
    with pytest.raises(LevelNotAvailable):
        await service.check_solution(user_id=1, level_id=1, user_answer=VALID_ANSWER)
    assert await service.upr.get_exp_points(1) == 70


async def test_check_solution_unknown_level(service):
    with pytest.raises(LevelNotFound):
        await service.check_solution(user_id=1, level_id=999, user_answer="a")


# ---------------- buy_level ----------------

async def test_buy_level_success_spends_cost_without_reward(service, session_factory):
    await service.unlock_first_levels(user_id=1)
    assert await service.upr.get_exp_points(1) == 50

    # level 1 cost=10, reward=20 -> balance must be 40, not 60
    dto = await service.buy_level(user_id=1, level_id=1)

    assert isinstance(dto, BuyLevelDTO)
    assert (dto.lid, dto.beat_status, dto.exp_points) == (1, "passed", 40)
    assert await service.upr.get_status(1, 1) == "passed"
    assert await service.upr.get_status(1, 2) == "unlocked"

    async with session_factory() as s:
        assert await UserProgressRepo(s).get_exp_points(1) == 40


async def test_buy_level_insufficient_funds_rolls_back_everything(service, session_factory):
    await service.unlock_first_levels(user_id=1)
    # user 2 has 10 exp, level 1 cost=10 so give scenario cost>balance via level 2 later;
    # here set user 1 exp to 5 by spending first
    await service.upr.spend_exp_points(1, 48)  # balance = 2
    await service.upr.session.commit()

    with pytest.raises(NotEnoughExpPoints):
        await service.buy_level(user_id=1, level_id=1)

    async with session_factory() as s:
        upr = UserProgressRepo(s)
        assert await upr.get_exp_points(1) == 2
        assert await upr.get_status(1, 1) == "unlocked"
        assert await upr.get_status(1, 2) is None


async def test_buy_level_out_of_order_rejected(service):
    await service.unlock_first_levels(user_id=1)
    with pytest.raises(LevelNotAvailable):
        await service.buy_level(user_id=1, level_id=2)
    assert await service.upr.get_exp_points(1) == 50


async def test_buy_level_unknown_level_rolls_back_cleanly(service, session_factory):
    await service.unlock_first_levels(user_id=1)
    with pytest.raises(LevelNotFound):
        await service.buy_level(user_id=1, level_id=9999)

    async with session_factory() as s:
        assert await UserProgressRepo(s).get_exp_points(1) == 50


async def test_buy_level_sequential_chain(service):
    await service.unlock_first_levels(user_id=1)
    await service.upr.add_exp_points(1, 100)  # balance = 150
    await service.upr.session.commit()

    b1 = await service.buy_level(user_id=1, level_id=1)  # cost 10 -> 140
    b2 = await service.buy_level(user_id=1, level_id=2)  # cost 20 -> 120
    assert (b1.exp_points, b2.exp_points) == (140, 120)
    assert await service.upr.get_status(1, 3) == "unlocked"


async def test_get_user_levels_service(service):
    await service.unlock_first_levels(user_id=1)
    levels = await service.get_user_levels(user_id=1, rid=1)
    assert len(levels) == 3
    assert levels[0].beat_status == "unlocked" and levels[0].cost == 10 and levels[0].reward == 20
    assert levels[1].beat_status == "locked"
    assert levels[0].lid == 1 and levels[0].rid == 1

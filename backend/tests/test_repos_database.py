import pytest
from sqlalchemy import select

from models.app import User, UserProgress
from repos.database import LoginRepo, ContentRepo, UserProgressRepo, ArticleRepo, PublicUsersRepo


# ---------------- Repo.transaction ----------------

async def test_transaction_commits_on_success(seeded_session, session_factory):
    repo = LoginRepo(seeded_session)
    async with repo.transaction():
        await repo.add_user("committed_user", "hash")

    async with session_factory() as s:
        assert await LoginRepo(s).get_user_id("committed_user") is not None


async def test_transaction_rolls_back_on_error(seeded_session, session_factory):
    repo = LoginRepo(seeded_session)
    with pytest.raises(RuntimeError, match="boom"):
        async with repo.transaction():
            await repo.add_user("rolled_back_user", "hash")
            raise RuntimeError("boom")

    async with session_factory() as s:
        assert await LoginRepo(s).get_user_id("rolled_back_user") is None


# ---------------- LoginRepo ----------------

async def test_login_repo_add_and_getters(seeded_session):
    repo = LoginRepo(seeded_session)
    new_id = await repo.add_user("charlie", "hashed_pw", age=30)

    assert new_id > 0
    assert await repo.get_user_id("charlie") == new_id
    assert await repo.get_password_hash("charlie") == "hashed_pw"
    assert await repo.get_user_credentials("charlie") == (new_id, "hashed_pw")

    row = await seeded_session.get(User, new_id)
    assert row.exp_point == 0
    assert row.age == 30


async def test_login_repo_add_user_without_age(seeded_session):
    repo = LoginRepo(seeded_session)
    uid = await repo.add_user("noage_user", "h")
    assert (await seeded_session.get(User, uid)).age is None


async def test_login_repo_unknown_user_returns_none(seeded_session):
    repo = LoginRepo(seeded_session)
    assert await repo.get_user_id("ghost") is None
    assert await repo.get_password_hash("ghost") is None
    assert await repo.get_user_credentials("ghost") is None


async def test_login_repo_delete_user_cascades_progress(seeded_session):
    upr = UserProgressRepo(seeded_session)
    await upr.unlock_first_levels(user_id=1)
    await LoginRepo(seeded_session).delete_user(1)

    assert await seeded_session.get(User, 1) is None
    rows = (await seeded_session.execute(select(UserProgress).where(UserProgress.uid == 1))).scalars().all()
    assert rows == []
    assert await seeded_session.get(User, 2) is not None


# ---------------- ContentRepo ----------------

async def test_content_repo_roadmaps_and_levels(seeded_session):
    cr = ContentRepo(seeded_session)
    roadmaps = await cr.get_roadmaps()
    assert {r.id for r in roadmaps} == {1, 2}

    levels_r1 = await cr.get_levels_by_roadmap(1)
    assert [lv.id for lv in levels_r1] == [1, 2, 3]
    assert levels_r1[0].cost == 10 and levels_r1[0].reward == 20

    assert await cr.get_levels_by_roadmap(999) == []
    assert (await cr.get_level(2)).title == "L2"
    assert await cr.get_level(999) is None


async def test_content_repo_empty_map(session):
    assert await ContentRepo(session).get_full_map() == {}


async def test_content_repo_full_map(seeded_session):
    full_map = await ContentRepo(seeded_session).get_full_map()
    assert set(full_map.keys()) == {1, 2}
    assert full_map[1]["roadmap_name"] == "linux"
    assert full_map[1]["difficulty"] == "beginners"
    assert [lv["level_num"] for lv in full_map[1]["levels"]] == [1, 2, 3]
    assert full_map[1]["levels"][0] == {
        "level_id": 1,
        "level_num": 1,
        "title": "L1",
        "description": "D1",
    }


# ---------------- UserProgressRepo ----------------

async def test_unlock_first_levels_scoped_and_only_level_num_one(seeded_session):
    upr = UserProgressRepo(seeded_session)
    await upr.unlock_first_levels(user_id=1)

    assert await upr.get_status(1, 1) == "unlocked"
    assert await upr.get_status(1, 4) == "unlocked"
    assert await upr.get_status(1, 2) is None
    assert await upr.get_status(2, 1) is None


async def test_get_status_scoped_by_user_and_level(seeded_session):
    upr = UserProgressRepo(seeded_session)
    seeded_session.add(UserProgress(uid=2, lid=1, beat_status="unlocked"))
    await seeded_session.flush()

    assert await upr.get_status(2, 1) == "unlocked"
    assert await upr.get_status(1, 1) is None
    assert await upr.get_status(2, 999) is None


async def test_exp_points_spend_add_get(seeded_session):
    upr = UserProgressRepo(seeded_session)
    assert await upr.get_exp_points(1) == 50

    assert await upr.spend_exp_points(user_id=1, cost=20) is True
    assert await upr.get_exp_points(1) == 30

    assert await upr.spend_exp_points(user_id=1, cost=31) is False
    assert await upr.get_exp_points(1) == 30

    assert await upr.spend_exp_points(user_id=1, cost=30) is True
    assert await upr.get_exp_points(1) == 0

    await upr.add_exp_points(user_id=1, amount=25)
    assert await upr.get_exp_points(1) == 25


async def test_unlock_next_level_scopes_user_and_roadmap_and_no_duplicates(seeded_session):
    upr = UserProgressRepo(seeded_session)
    await upr.unlock_first_levels(user_id=1)
    await upr.unlock_first_levels(user_id=2)

    next_id = await upr.unlock_next_level(user_id=1, level_id=1)
    assert next_id == 2
    assert await upr.get_status(1, 1) == "passed"
    assert await upr.get_status(1, 2) == "unlocked"
    # other users and other roadmaps untouched
    assert await upr.get_status(2, 1) == "unlocked"
    assert await upr.get_status(1, 4) == "unlocked"

    # repeated call does not duplicate progress row for level 2
    await upr.unlock_next_level(user_id=1, level_id=1)
    count_rows = (await seeded_session.execute(select(UserProgress).where(UserProgress.uid == 1, UserProgress.lid == 2))).scalars().all()
    assert len(count_rows) == 1


async def test_unlock_next_level_last_level_returns_none_and_marks_passed(seeded_session):
    upr = UserProgressRepo(seeded_session)
    await upr.unlock_first_levels(user_id=1)
    await upr.unlock_next_level(user_id=1, level_id=1)
    assert await upr.get_next_available_level_num(1, 1) == 2

    await upr.unlock_next_level(user_id=1, level_id=2)
    assert await upr.get_next_available_level_num(1, 1) == 3

    last_next = await upr.unlock_next_level(user_id=1, level_id=3)
    assert last_next is None
    assert await upr.get_status(1, 3) == "passed"
    assert await upr.get_next_available_level_num(1, 1) is None
    assert await upr.get_next_available_level_num(1, 2) == 1


# ---------------- ArticleRepo ----------------

async def test_article_repo_get_and_limit(seeded_session):
    ar = ArticleRepo(seeded_session)
    assert (await ar.get_article(2)).title == "Beta"
    assert await ar.get_article(999) is None

    latest2 = await ar.get_latest_articles(limit=2)
    assert [a.title for a in latest2] == ["Gamma SQL", "Beta"]
    assert await ar.get_latest_articles(limit=10) != []


async def test_article_repo_search_pattern(seeded_session):
    ar = ArticleRepo(seeded_session)
    found = await ar.search_by_pattern("Gamma")
    assert [a.id for a in found] == [3]

    assert await ar.search_by_pattern("NonExistingTitleXYZ") == []
    many = await ar.search_by_pattern("", limit=2)
    assert len(many) == 2


# ---------------- PublicUsersRepo ----------------

async def test_public_users_repo(seeded_session):
    pur = PublicUsersRepo(seeded_session)
    top = await pur.users_by_exp_points(limit=1)
    assert len(top) == 1
    assert top[0][0] == "alice" and top[0][1] == 50
    assert len(top[0]) == 2
    login, exp = top[0]
    assert isinstance(login, str) and isinstance(exp, int)

    profile = await pur.get_user_profile(1)
    assert profile[0] == "alice"
    assert profile[1] == 50
    assert profile[2] is not None

    assert await pur.get_user_profile(9999) is None


async def test_get_user_levels_with_status(seeded_session):
    upr = UserProgressRepo(seeded_session)
    await upr.unlock_first_levels(user_id=1)
    await upr.unlock_next_level(user_id=1, level_id=1)

    rows = await upr.get_user_levels_with_status(user_id=1)
    assert len(rows) == 5
    assert [(r["rid"], r["level_num"]) for r in rows] == [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2)]
    by_lid = {r["lid"]: r["beat_status"] for r in rows}
    assert by_lid == {1: "passed", 2: "unlocked", 3: "locked", 4: "unlocked", 5: "locked"}
    assert all({"cost", "reward", "title"} <= set(r) for r in rows)

    only_r1 = await upr.get_user_levels_with_status(user_id=1, rid=1)
    assert [r["lid"] for r in only_r1] == [1, 2, 3]
    assert await upr.get_user_levels_with_status(user_id=1, rid=999) == []

    # other user's progress must not leak
    user2_rows = await upr.get_user_levels_with_status(user_id=2)
    assert all(r["beat_status"] == "locked" for r in user2_rows)

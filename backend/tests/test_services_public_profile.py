from datetime import datetime
from unittest.mock import AsyncMock

import pytest

from services.public_profile import PublicProfileService, RatingDTO, UserProfileDTO
from errors.custom_errors import ProfileNotFound, InvalidProfileData


def make_repo(profile=None, users=None):
    repo = AsyncMock()
    repo.get_user_profile = AsyncMock(return_value=profile)
    repo.users_by_exp_points = AsyncMock(return_value=users or [])
    return repo


async def test_get_rating_maps_dtos_and_limit():
    repo = make_repo(users=[("bob", 10), ("alice", 50)])
    svc = PublicProfileService(repo)

    res = await svc.get_rating()

    repo.users_by_exp_points.assert_awaited_once_with(limit=50)
    assert res == [RatingDTO(login="bob", exp_points=10), RatingDTO(login="alice", exp_points=50)]


@pytest.mark.parametrize(
    "bad_rows",
    [
        [("only_one",)],
        [("bob", 10, "extra")],
        [("bob", "not_int")],
        [(123, 10)],
    ],
)
async def test_get_rating_invalid_rows(bad_rows):
    svc = PublicProfileService(make_repo(users=bad_rows))
    with pytest.raises(InvalidProfileData):
        await svc.get_rating()


async def test_get_user_profile_success():
    ts = datetime(2024, 5, 1, 12, 0)
    repo = make_repo(profile=("alice", 50, ts))
    svc = PublicProfileService(repo)

    dto = await svc.get_user_profile(1)
    repo.get_user_profile.assert_awaited_once_with(1)
    assert dto == UserProfileDTO(login="alice", exp_points=50, created_at=ts)


async def test_get_user_profile_not_found_raises():
    svc = PublicProfileService(make_repo(profile=None))
    with pytest.raises(ProfileNotFound):
        await svc.get_user_profile(999)


@pytest.mark.parametrize(
    "bad_profile",
    [
        ("alice", 50),
        ("alice", 50, datetime.now(), "extra"),
        (None, 50, datetime.now()),
        ("alice", "50", datetime.now()),
        ("alice", 50, "2024-01-01"),
    ],
)
async def test_get_user_profile_invalid_shape_or_types(bad_profile):
    svc = PublicProfileService(make_repo(profile=bad_profile))
    with pytest.raises(InvalidProfileData):
        await svc.get_user_profile(1)

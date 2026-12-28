import pytest

from crypto.password import match_password
from repos.database import LoginRepo
from services.register import RegisterService, SignIn, SignUp, DeleteAccount
from errors.custom_errors import UserNotFound, InvalidCredentialsError, AccountConflict


@pytest.fixture
def service(seeded_session, jwt_repo):
    return RegisterService(lr=LoginRepo(seeded_session), jwt_repo=jwt_repo)


async def test_register_success_hashes_password_and_returns_jwt(service, session_factory, jwt_repo):
    uid, token = await service.register(SignUp(login="newuser", password="secret-pass", age=21))

    assert isinstance(uid, int) and uid > 0
    payload = jwt_repo.decode_jwt(token)
    assert payload["id"] == str(uid)

    async with session_factory() as s:
        # register() delegates commit to the caller
        assert await LoginRepo(s).get_user_id("newuser") is None

    await service.lr.session.commit()
    async with session_factory() as s:
        lr = LoginRepo(s)
        stored_hash = await lr.get_password_hash("newuser")
        assert stored_hash != "secret-pass"
        assert match_password("secret-pass", stored_hash)


async def test_register_duplicate_login_raises_conflict(service):
    await service.register(SignUp(login="carol_unique", password="some-pass"))
    with pytest.raises(AccountConflict):
        await service.register(SignUp(login="carol_unique", password="other-pass"))


async def test_refresh_success_returns_valid_token(service, jwt_repo):
    token = await service.refresh(SignIn(login="alice", password="alice-pass"))
    assert jwt_repo.decode_jwt(token)["id"] == "1"


async def test_refresh_unknown_user(service):
    with pytest.raises(UserNotFound):
        await service.refresh(SignIn(login="nobody", password="whatever"))


async def test_refresh_wrong_password(service):
    with pytest.raises(InvalidCredentialsError):
        await service.refresh(SignIn(login="alice", password="wrong-pass"))


async def test_delete_account_success_removes_user(service):
    await service.delete_account(DeleteAccount(login="alice", password="alice-pass"))
    assert await service.lr.get_user_id("alice") is None


async def test_delete_account_wrong_password_keeps_user(service):
    with pytest.raises(InvalidCredentialsError):
        await service.delete_account(DeleteAccount(login="alice", password="bad-pass"))
    assert await service.lr.get_user_id("alice") == 1


async def test_delete_account_unknown_user(service):
    with pytest.raises(UserNotFound):
        await service.delete_account(DeleteAccount(login="ghost", password="whatever"))

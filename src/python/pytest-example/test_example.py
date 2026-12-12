from unittest.mock import create_autospec

import pytest
from model import User, UserRepository, UserService


@pytest.fixture
def ada() -> User:
    return User("Ada", "Lovelace", "alove@example.org")


def test_display_name_is_formatted():
    user = User("Charles", "Chen", "chrlschn@example.org")

    assert user.display_name == "Charles Chen"


def test_handle_is_email_with_at(ada: User):
    assert ada.display_name == "Ada Lovelace"
    assert ada.handle == "@alove"


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        ("alove@example.org", "@alove"),
        ("chrlschn@example.org", "@chrlschn"),
        ("a.b+tag@example.org", "@a.b+tag"),
    ],
)
def test_handle_for_many_emails(email: str, expected: str):
    user = User("Any", "One", email)

    assert user.handle == expected


def test_save_user_to_database(ada: User):
    repo = create_autospec(UserRepository, instance=True)
    repo.save_to_db.return_value = "Saved (mock)"

    service = UserService(repo)
    msg = service.save_user(ada)

    assert msg == "Saved (mock)"
    repo.save_to_db.assert_called_once_with(ada)


async def test_save_user_async(ada: User):
    repo = create_autospec(UserRepository, instance=True)
    repo.save_to_db_async.return_value = "Saved (mock)"

    service = UserService(repo)
    msg = await service.save_user_async(ada)

    assert msg == "Saved (mock)"


def test_autospec_rejects_methods_that_do_not_exist(ada: User):
    repo = create_autospec(UserRepository, instance=True)

    with pytest.raises(AttributeError):
        repo.save_to_databse(ada)  # typo: no such method

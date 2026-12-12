from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    first_name: str
    last_name: str
    email: str

    @property
    def display_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    @property
    def handle(self) -> str:
        return f"@{self.email.split('@')[0]}"


class UserRepository:
    # No `virtual` needed: Python lets a test replace any attribute
    def save_to_db(self, user: User) -> str:
        # TODO: Actual database save.
        return "Saved (real)"

    async def save_to_db_async(self, user: User) -> str:
        # TODO: Actual (async) database save.
        return "Saved (real)"


class UserService:
    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    def save_user(self, user: User) -> str:
        # TODO: Do validation, prepare model, etc.
        return self.user_repository.save_to_db(user)

    async def save_user_async(self, user: User) -> str:
        return await self.user_repository.save_to_db_async(user)

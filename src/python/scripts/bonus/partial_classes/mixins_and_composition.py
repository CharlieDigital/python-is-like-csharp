# Demonstrates: splitting a large class with mixins and composition (no partial classes)
# Guide: docs/pages/bonus/partial-classes.md#managing-large-classes
# Run:   uv run python src/python/scripts/bonus/partial_classes/mixins_and_composition.py  # noqa: E501

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class User:
    id: str
    name: str


# 📃 user_repository/base.py
class UserRepositoryBase(ABC):
    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    # 👇 Abstract method behaves like a "contract"
    @abstractmethod
    def delete(self, id: str) -> None: ...


# 📃 user_repository/read.py to break out all reads
class ReadMixin(UserRepositoryBase):
    def read_all(self) -> list[User]:
        return list(self._users.values())

    def read_some(self, prefix: str) -> list[User]:
        return [u for u in self._users.values() if u.name.startswith(prefix)]


# 📃 user_repository/write.py to break out all writes
class WriteMixin(UserRepositoryBase):
    def create(self, user: User) -> None:
        self._users[user.id] = user

    def update(self, user: User) -> None:
        self._users[user.id] = user


# 📃 user_repository/delete.py to break out all deletions
class DeleteMixin(UserRepositoryBase):
    def delete(self, id: str) -> None:
        self._users.pop(id, None)


# 📃 user_repository/__init__.py glues the pieces together
class UserRepository(ReadMixin, WriteMixin, DeleteMixin):
    pass


repository = UserRepository()
repository.create(User("1", "Ada"))
repository.create(User("2", "Alan"))
repository.delete("2")

print(repository.read_all())  # [User(id='1', name='Ada')]
print(type(repository).__mro__[1:4])  # The merge order Python uses

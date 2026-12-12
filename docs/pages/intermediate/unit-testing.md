# Unit Testing

Both Python and C# have mature unit testing libraries, and both have one tool that most teams end up using.

With Python, that is **pytest**.  The standard library also ships `unittest`, which is a class-based, xUnit-style framework (it even uses `setUp()` and `tearDown()`).  You will see it in older code bases, and pytest happily runs it.  In C#, you pick from **xUnit**, **NUnit**, **TUnit**, and Microsoft's first party **MSTest**.  There isn't much variation between the C# options, but there are philosophical differences in how they handle setup and teardown.  xUnit uses the constructor and `IDisposable`, for example.

The style is the bigger difference.  C# test frameworks are **class-based** and mark tests with **attributes** (`[Test]`).  pytest is **function-based**: a test is any function named `test_*` in a file named `test_*.py`, assertions are plain `assert` statements, and setup is done by **fixtures** that are injected by parameter name.

## Setup

For Python, use [pytest](https://docs.pytest.org/) and for C#, give an up-and-coming library [TUnit](https://thomhurst.github.io/TUnit/) a try!

<CodeSplitter>
  <template #left>

```shell
# /src/python/pytest-example
uv init --bare
uv add --dev pytest pytest-asyncio

# Mac, Linux
touch model.py
touch test_example.py

# Windows (PowerShell)
New-Item model.py
New-Item test_example.py
```

  </template>
  <template #right>

```shell
# /src/csharp/tunit-example
dotnet new classlib
dotnet add package TUnit # For unit testing
dotnet add package NSubstitute # For mocking

# Mac, Linux
mv Class1.cs Example.Test.cs
touch Model.cs

# Windows
ren Class1.cs Example.Test.cs
New-Item Model.cs

# At the root
dotnet sln add src/csharp/tunit-example
```

  </template>
</CodeSplitter>

Python needs no test project.  The tests are just more `.py` files, and you run them with `uv run pytest`.  The only configuration needed is for async tests:

```toml
# pyproject.toml
[tool.pytest.ini_options]
asyncio_mode = "auto"  # `async def test_...` just works
```

On the C# side, TUnit 1.x runs on [`Microsoft.Testing.Platform`](https://learn.microsoft.com/en-us/dotnet/core/testing/microsoft-testing-platform-intro), so with .NET 11 the test project is an executable you run directly with `dotnet run --project src/csharp/tunit-example` (or via `dotnet test` if you opt into the Microsoft.Testing.Platform runner in `global.json`).

::: tip Source code
💡 The source code for this walkthrough is available in GitHub [for Python](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/python/pytest-example) and [for .NET](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/csharp/tunit-example).
:::

Pytest has several useful features:

1. The failure output is excellent.  pytest rewrites `assert a == b` so it shows a diff of the two sides, with no assertion library to learn.
2. It has strong options for selecting tests: `-k "handle"` filters by name, `--lf` re-runs only the last failures, `-x` stops at the first failure, and `-n auto` (with `pytest-xdist`) runs tests in parallel.
3. For a watch mode, the `pytest-watcher` plugin gives you `ptw`, which re-runs on save.

## Basics

Create a simple model and a simple set of tests.

<CodeSplitter>
  <template #left>

```python{24,30}
# 📄 model.py
from dataclasses import dataclass

@dataclass(frozen=True)
class User:
    first_name: str
    last_name: str
    email: str

    @property
    def display_name(self) -> str:
        return (
            f"{self.first_name} "
            f"{self.last_name}"
        )

    @property
    def handle(self) -> str:
        return f"@{self.email.split('@')[0]}"

# 📄 test_example.py
from model import User

def test_display_name_is_formatted():
    user = User("Charles", "Chen",
                "chrlschn@example.org")

    assert user.display_name == "Charles Chen"

def test_handle_is_email_with_at():
    user = User("Ada", "Lovelace",
                "alove@example.org")

    assert user.display_name == "Ada Lovelace"
    assert user.handle == "@alove"

# uv run pytest 👈
# 2 passed in 0.01s
# ------------------------------
# uv run ptw 👈 Test with watch mode
```

  </template>
  <template #right>

```csharp{16,25}
// 📄 Model.cs
public record User(
  string FirstName,
  string LastName,
  string Email
) {
  public string DisplayName =>
    $"{FirstName} {LastName}";

  public string Handle =>
    $"@{Email.Split('@')[0]}";
}

// 📄 Example.Test.cs
public class User_Creation {
  [Test]
  public async Task Display_Name_Is_Formatted() {
    var user = new User("Charles", "Chen",
      "chrlschn@example.org");

    await Assert.That(user.DisplayName)
      .IsEqualTo("Charles Chen");
  }

  [Test]
  public async Task Handle_Is_Email_With_At() {
    var user = new User("Ada", "Lovelace",
      "alove@example.org");

    await Assert.That(user.Handle)
      .IsEqualTo("@alove");
  }
}

// dotnet run 👈
// Test summary: total: 2, failed: 0
// ------------------------------
// dotnet watch test 👈 Watch mode
```

  </template>
</CodeSplitter>

::: info Tests are functions, not classes
In C#, tests are always organized into classes and decorated with attributes like `[Test]`.  In pytest, a test is a plain function and the **name** is the marker (`test_` prefix).  You *can* group tests in a class (`class TestUser:`), but there is no base class, no `__init__`, and no decorator.  Most Python projects use plain functions and group them by file.

`assert user.handle == "@alove"` is a plain Python `assert`.  pytest rewrites it at import time so a failure prints both sides.  TUnit uses a fluent, awaitable `await Assert.That(x).IsEqualTo(y)`.
:::

In Python, it is common to place tests in a `tests/` folder next to `src/` (or right beside the code in small projects).  Nothing is compiled, so there is no build step to exclude the tests from.  You package and deploy only the folders you list, so the tests do not ship unless you add them.

In C#, tests normally live in a separate project, because `.cs` files compile into the `.dll`.  They *can* sit beside the code if you exclude them in the `.csproj` for release builds:

```xml
<!--
See: /src/csharp/ef-api/ef-api.csproj
-->
<Project>
  <!-- Remove .Test.cs files on release build -->
  <ItemGroup Condition="'$(Configuration)' == 'Release'">
    <Compile Remove="**\*.Tests.cs" />
  </ItemGroup>
</Project>
```

## Fixtures and Parameters

Fixtures are the biggest difference from C# test frameworks.  A **fixture** is a function that builds something a test needs.  A test asks for it by naming a parameter, and pytest passes in the result.  If the fixture uses `yield`, everything after the `yield` runs as teardown.  It is dependency injection for tests.

<CodeSplitter>
  <template #left>

```python
from collections.abc import Iterator
import pytest

@pytest.fixture
def ada() -> Iterator[User]:
    print("setup")
    yield User("Ada", "Lovelace",
               "alove@example.org")
    print("teardown")  # after the test

# 👇 Injected by parameter name
def test_handle(ada: User):
    assert ada.handle == "@alove"

# Other fixture scopes: "module",
# "session"; share them in conftest.py
@pytest.fixture(scope="session")
def expensive() -> int:
    return 42
```

  </template>
  <template #right>

```csharp
public class User_Tests {
  User _ada = null!;

  [Before(Test)] // 👈 Setup
  public void Setup() {
    _ada = new("Ada", "Lovelace",
      "alove@example.org");
  }

  [After(Test)] // 👈 Teardown
  public void Teardown() { }

  [Test]
  public async Task Handle() {
    await Assert.That(_ada.Handle)
      .IsEqualTo("@alove");
  }

  // [Before(Class)], [Before(Assembly)]
  // are the wider scopes
}
```

  </template>
</CodeSplitter>

A fixture can depend on other fixtures (just add parameters to the fixture function), and fixtures in a `conftest.py` file are visible to every test in that folder without an import.  In TUnit, the closest tools are the `[Before]` and `[After]` hooks and [`[ClassDataSource<T>]`](https://thomhurst.github.io/TUnit/docs/test-lifecycle/class-data-source/) for injecting shared objects.  The FastAPI and Litestar pages use a `client` fixture the same way.

pytest also gives you built-in fixtures for common needs: `tmp_path` (a temp directory), `monkeypatch` (temporary attribute and environment changes), `capsys` (capture stdout), and `caplog` (capture logs).

### Parameterized Tests

<CodeSplitter>
  <template #left>

```python
@pytest.mark.parametrize(
    ("email", "expected"),
    [
        ("alove@example.org", "@alove"),
        ("chrlschn@example.org", "@chrlschn"),
        ("a.b+tag@example.org", "@a.b+tag"),
    ],
)
def test_handle_for_many_emails(
    email: str, expected: str
):
    user = User("Any", "One", email)

    assert user.handle == expected
```

  </template>
  <template #right>

```csharp
[Test]
[Arguments("alove@example.org", "@alove")]
[Arguments("chrlschn@example.org", "@chrlschn")]
[Arguments("a.b+tag@example.org", "@a.b+tag")]
public async Task Handle_For_Many_Emails(
  string email, string expected
) {
  var user = new User("Any", "One", email);

  await Assert.That(user.Handle)
    .IsEqualTo(expected);
}
```

  </template>
</CodeSplitter>

`@pytest.mark.parametrize` is a **decorator that registers data** and pytest expands the function into one test per row.  TUnit's `[Arguments]` is an **attribute** read by the test engine.  This is a nice small example of the difference covered in [Decorators vs Attributes](./decorators-vs-attributes.md).  For larger data sets, TUnit has `[MethodDataSource]`, and pytest takes any list (or `pytest.param(..., id="name")` to name the case).

## Mocking

Expand the model with a service and repository that interfaces with the database.

For unit tests, replace the `UserRepository` with a mock to avoid database writes.

Python ships with [`unittest.mock`](https://docs.python.org/3/library/unittest.mock.html) in the standard library, and pytest works with it directly.  For C#, use [NSubstitute](https://nsubstitute.github.io/).

<CodeSplitter>
  <template #left>

```python{21-26}
# 📄 model.py
class UserRepository:
    def save_to_db(self, user: User) -> str:
        # TODO: Actual database save.
        return "Saved (real)"

class UserService:
    def __init__(
        self, repo: UserRepository
    ) -> None:
        self.repo = repo

    def save_user(self, user: User) -> str:
        # TODO: Validation, prepare model.
        return self.repo.save_to_db(user)

# 📄 test_example.py
from unittest.mock import create_autospec

def test_save_user_to_database(ada: User):
    repo = create_autospec(
        UserRepository, instance=True
    )
    repo.save_to_db.return_value = (
        "Saved (mock)"
    )

    service = UserService(repo)
    msg = service.save_user(ada)

    assert msg == "Saved (mock)"
    repo.save_to_db.assert_called_once_with(ada)
```

  </template>
  <template #right>

```csharp{3,4,23,24}
// 📄 Model.cs
public class UserRepository {
  // 👇 Important: this needs to be virtual
  public virtual string SaveToDb(User user) {
    // TODO: Actual database save.
    return "Saved (real)";
  }
}

public class UserService(UserRepository repo) {
  public string SaveUser(User user) {
    // TODO: Validation, prepare model.
    return repo.SaveToDb(user);
  }
}

// 📄 Example.Test.cs
[Test]
public async Task Save_User_To_Database() {
  var user = new User("Ada", "Lovelace",
    "alove@example.org");

  var mockRepo = Substitute.For<UserRepository>();
  mockRepo.SaveToDb(user).Returns("Saved (mock)");

  var service = new UserService(mockRepo);
  var msg = service.SaveUser(user);

  await Assert.That(msg)
    .IsEqualTo("Saved (mock)");
}
```

  </template>
</CodeSplitter>

On the C# side, it is very important to note that unit testing requires that entities that need mocking are either implemented from interfaces OR have [`virtual` members](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/keywords/virtual) which allow the member to be overridden in an inheriting class.  What mocking frameworks in C# do is create a proxy that inherits from the class and replaces the original call.

In Python, there is no `virtual`.  Any attribute on any object can be replaced at runtime, so `unittest.mock` can swap anything.  That freedom has a cost: a plain `MagicMock()` accepts every call, including typos.  Use **`create_autospec`** (or `mock.patch(..., autospec=True)`) so the mock copies the real signature.  Calling `repo.save_to_databse(user)` then raises `AttributeError`, and calling `repo.save_to_db()` with the wrong arguments raises `TypeError`.

::: tip Idiomatic Python: prefer a fake over a mock
Mocks couple a test to *how* the code calls its dependency.  A lot of Python code gets better tests with a tiny hand-written **fake** that satisfies a `Protocol`:

<CodeSplitter>
  <template #left>

```python
class FakeRepo:
    def __init__(self) -> None:
        self.saved: list[User] = []

    def save_to_db(self, user: User) -> str:
        self.saved.append(user)
        return "Saved (fake)"

service = UserService(FakeRepo())
```

  </template>
  <template #right>

```csharp
interface IUserRepository {
  string SaveToDb(User user);
}

class FakeRepo : IUserRepository {
  public List<User> Saved { get; } = [];

  public string SaveToDb(User user) {
    Saved.Add(user);
    return "Saved (fake)";
  }
}

// Inject FakeRepo into a service that accepts
// IUserRepository.
```

  </template>
</CodeSplitter>

The test then asserts on the *outcome* (`repo.saved == [ada]`).  Reach for `unittest.mock` when the dependency is large, external, or hard to fake.
:::

For web apps, FastAPI and Litestar have built-in override points (`app.dependency_overrides`, and passing `dependencies={...}` to a test app).  See [FastAPI vs Minimal API](./fastapi-vs-minimal-api.md) and [Litestar vs Controller API](./litestar-vs-controller-api.md).

## Async Tests

TUnit tests are `async Task` by default.  With `pytest-asyncio` and `asyncio_mode = "auto"`, you can write `async def` tests and `await` inside them with no marker.  `create_autospec` knows which methods are `async def` and hands back an async mock for those.

<CodeSplitter>
  <template #left>

```python
async def test_save_user_async(ada: User):
    repo = create_autospec(
        UserRepository, instance=True
    )
    repo.save_to_db_async.return_value = (
        "Saved (mock)"
    )
    service = UserService(repo)
    msg = await service.save_user_async(ada)
    assert msg == "Saved (mock)"
```

  </template>
  <template #right>

```csharp
[Test]
public async Task SaveUserAsync() {
  var ada = new User("Ada", "Lovelace",
    "alove@example.org");
  var repo = Substitute.For<UserRepository>();
  repo.SaveToDbAsync(ada)
    .Returns(Task.FromResult("Saved (mock)"));
  var service = new UserService(repo);
  var msg = await service.SaveUserAsync(ada);
  await Assert.That(msg)
    .IsEqualTo("Saved (mock)");
}
```

  </template>
</CodeSplitter>

The model, the fixtures, parameterization, and async variants are all in [`pytest-example`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/python/pytest-example), and `uv run pytest src/python/pytest-example` runs them.

## Python Unit Testing Tools

- Test runner:
  - [pytest](https://docs.pytest.org/)
    - [pytest-asyncio](https://pytest-asyncio.readthedocs.io/) (async tests)
    - [pytest-xdist](https://pytest-xdist.readthedocs.io/) (parallel runs)
    - [pytest-cov](https://pytest-cov.readthedocs.io/) (coverage)
    - [pytest-watcher](https://github.com/olzhasar/pytest-watcher) (watch mode)
  - [unittest](https://docs.python.org/3/library/unittest.html) (standard library)
- Assertions:
  - plain `assert`, `pytest.raises()`, and `pytest.approx()` (built in)
  - [inline-snapshot](https://15r10nk.github.io/inline-snapshot/) and [syrupy](https://github.com/syrupy-project/syrupy) (snapshot testing)
- Mocking:
  - [unittest.mock](https://docs.python.org/3/library/unittest.mock.html) (standard library)
  - [pytest-mock](https://github.com/pytest-dev/pytest-mock) (a `mocker` fixture around `unittest.mock`)
  - [respx](https://lundberg.github.io/respx/) (mock `httpx` calls)
- Property-based testing:
  - [Hypothesis](https://hypothesis.readthedocs.io/) generates inputs and shrinks failures to the smallest case

## C# Unit Testing Tools

- Fluent assertions:
  - [Shouldly](https://docs.shouldly.org/)
  - [FluentAssertions](https://fluentassertions.com/introduction)
- Unit tests:
  - [XUnit](https://xunit.net/#documentation)
    - [ScenarioTests](https://github.com/koenbeuk/ScenarioTests)
  - [NUnit](https://docs.nunit.org/)
  - [TUnit](https://thomhurst.github.io/TUnit/)
- Mocking
  - [Moq](https://github.com/devlooped/moq)
  - [NSubstitute](https://nsubstitute.github.io/)
  - [FakeItEasy](https://fakeiteasy.github.io/docs/8.3.0/)

# Databases and ORMs

An object-relational mapper (ORM) helps bridge application objects and relational tables. ORMs map query results to domain models, simplify reads and writes, and often provide schema migration tools or integrations for tracking database changes. You still need to understand the SQL and database behavior underneath those objects.

Microsoft provides [**Entity Framework Core (EF Core)**](https://learn.microsoft.com/en-us/ef/core/), a first-party ORM with support for many database providers. Other .NET choices include [**NHibernate**](https://nhibernate.info/), a full ORM, and [**Dapper**](https://github.com/DapperLib/Dapper), a micro-ORM that maps query results while leaving SQL in your hands.

In Python, [**SQLAlchemy 2.0**](https://docs.sqlalchemy.org/en/20/) is a dominant ORM and also provides Core, a SQL expression toolkit that can be used without the ORM. [**SQLModel**](https://sqlmodel.tiangolo.com/), from the creator of FastAPI, brings Pydantic and SQLAlchemy together. The [**Django ORM**](https://docs.djangoproject.com/en/stable/topics/db/queries/) is a batteries-included, ActiveRecord-style option for Django apps.

For smaller projects or async applications, consider [**Peewee**](https://docs.peewee-orm.com/), [**Tortoise ORM**](https://tortoise.github.io/), or direct PostgreSQL access with [**asyncpg**](https://magicstack.github.io/asyncpg/current/) and [**psycopg 3**](https://www.psycopg.org/psycopg3/docs/). The last two are database drivers rather than ORMs, so you write the SQL and handle object mapping yourself.

This page compares SQLAlchemy 2.0 (plus SQLModel) with EF Core, including how LINQ makes typed CRUD queries fluid. SQLAlchemy separates its SQL expression language from its ORM; EF Core tracks entities in a `DbContext`.

Use a race results example: runners enter races, and a result records a position and time. The Python companion uses SQLAlchemy 2.0 style mappings and SQLite by default. The C# companion uses EF Core and PostgreSQL. Those provider choices matter when comparing SQL, types, and migrations.

::: tip A focus on productivity
Look for the notes on LINQ, change tracking, and migrations. EF Core can reduce repetitive database code, especially when a team keeps its models and queries strongly typed.
:::

::: tip Source code
See [`sqlalchemy-api`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/python/sqlalchemy-api/) and [`ef-api`](https://github.com/CharlieDigital/python-is-like-csharp/tree/main/src/csharp/ef-api/). The snippets below shorten the existing models or illustrate additions such as Alembic migrations. They are not all complete files.
:::

## Install and Connect

The Python app creates an engine and opens sessions against it. The C# app configures a provider on its context. An engine manages connections; a session represents a unit of work. A `DbContext` plays a role similar to a session.

<CodeSplitter>
  <template #left>

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

engine = create_engine("sqlite:///race.db")

with Session(engine) as session:
    # Query or change entities here.
    pass
```

  </template>
  <template #right>

```csharp
public class Database(DbConfig config)
  : DbContext {
  public DbSet<Runner> Runners { get; set; }
    = null!;

  protected override void OnConfiguring(
    DbContextOptionsBuilder options
  ) {
    options.UseNpgsql(config.ConnectionString);
  }
}
```

  </template>
</CodeSplitter>

The actual Python `make_engine` also configures a shared connection for in-memory SQLite tests. The C# context adds a naming convention and diagnostics. The snippets leave out those options so that connection setup is easier to see.

Keep database credentials in configuration or a secret store, not in source code. Enable sensitive data logging only in a controlled development environment; it can put parameter values in logs.

::: info EF Core 11
This guide targets .NET 11 and EF Core 11; see [what's new in EF Core 11](https://learn.microsoft.com/en-us/ef/core/what-is-new/ef-core-11.0/whatsnew) and keep your database provider (such as `Npgsql.EntityFrameworkCore.PostgreSQL`) matched to your EF Core major version.
:::

## Map a Model

SQLAlchemy's `Mapped` annotations describe the Python attribute and help derive column information. `mapped_column` supplies details such as a primary key or index. EF Core discovers properties by convention and can use attributes or fluent configuration for additional details.

<CodeSplitter>
  <template #left>

```python{10-17}
from sqlalchemy.orm import (
    DeclarativeBase, Mapped, mapped_column,
)

class Base(DeclarativeBase):
    pass

class Runner(Base):
    __tablename__ = "runner"
    id: Mapped[int] = mapped_column(
        primary_key=True
    )
    name: Mapped[str]
    email: Mapped[str] = mapped_column(
        index=True
    )
    country: Mapped[str]
```

  </template>
  <template #right>

```csharp{1,3-6}
[Index(nameof(Email))]
public class Runner {
  public int Id { get; set; }
  public required string Name { get; set; }
  public required string Email { get; set; }
  public required string Country { get; set; }
}
```

  </template>
</CodeSplitter>

The C# entity in the repository also has navigation properties and an identity annotation. SQLAlchemy's `Mapped[str]` normally produces a non-nullable column; `Mapped[str | None]` describes a nullable one. Existing database schemas and explicit column options can alter those defaults, so inspect the migration.

An ORM entity is not automatically a safe API response. The C# model uses `JsonIgnore` on navigations. The Python API uses separate response models. Choose the fields a client may see rather than exposing an entire tracked object graph.

## Relationships

A race result has a composite key and foreign keys to a runner and a race. The Python app declares relationships with `back_populates`. EF Core uses navigation properties and foreign keys to discover the relationship.

<CodeSplitter>
  <template #left>

```python
class RaceResult(Base):
    __tablename__ = "race_result"
    runner_id: Mapped[int] = mapped_column(
        ForeignKey("runner.id"),
        primary_key=True,
    )
    race_id: Mapped[int] = mapped_column(
        ForeignKey("race.id"),
        primary_key=True,
    )
    position: Mapped[int]
    runner: Mapped[Runner] = relationship(
        back_populates="race_results"
    )
```

  </template>
  <template #right>

```csharp
[PrimaryKey(nameof(RunnerId), nameof(RaceId))]
public class RaceResult {
  public int RunnerId { get; set; }
  public int RaceId { get; set; }
  public Runner Runner { get; set; } = null!;
  public Race Race { get; set; } = null!;
  public int Position { get; set; }
}
```

  </template>
</CodeSplitter>

The full models include the remaining result fields and both sides of the relationship. SQLAlchemy also exposes a read-only `races` relationship through the result table. Use the result entity to add or change a result, since the skip relationship is `viewonly=True`.

A composite key prevents two result rows with the same runner and race. It does not enforce every business rule, such as an exclusive finishing position. Add database constraints for invariants that must hold under concurrent writes.

## SQLModel

[SQLModel](https://sqlmodel.tiangolo.com/) combines SQLAlchemy mapping with Pydantic models. The companion includes an alternative set of SQLModel classes, separate from the SQLAlchemy models used by its running API.

<CodeSplitter>
  <template #left>

```python
from sqlmodel import Field, SQLModel

class RunnerBase(SQLModel):
    name: str
    email: str = Field(index=True)
    country: str

class Runner(RunnerBase, table=True):
    id: int | None = Field(
        default=None, primary_key=True
    )

class RunnerCreate(RunnerBase):
    pass

class RunnerPublic(RunnerBase):
    id: int
```

  </template>
  <template #right>

```csharp
public record RunnerCreate(
  string Name,
  string Email,
  string Country
);

public record RunnerPublic(
  int Id,
  string Name,
  string Email,
  string Country
);
```

  </template>
</CodeSplitter>

`RunnerCreate` excludes the generated ID; `RunnerPublic` requires one. The table model permits `None` before the database assigns the ID. The C# records illustrate separate transport types; they are not in the EF companion.

::: tip Idiomatic Python
A Pydantic or SQLModel request type is often clearer than passing an ORM object directly through every layer. Use a separate input model for fields clients may set and a response model for fields they may read. A single class can be convenient, but it can also expose fields unintentionally.
:::

## Add and Save

A session tracks an added entity. `commit()` flushes pending changes and commits the transaction. EF Core tracks an entity added to a context and writes changes with `SaveChangesAsync()`.

<CodeSplitter>
  <template #left>

```python{9-11}
with Session(engine) as session:
    runner = Runner(
        name="Ada Lovelace",
        email="ada@example.com",
        country="GB",
    )

    # 👇 Stage, commit, then reload DB ID
    session.add(runner)
    session.commit()
    session.refresh(runner)
    print(runner.id)
```

  </template>
  <template #right>

```csharp{8-9}
var runner = new Runner {
  Name = "Ada Lovelace",
  Email = "ada@example.com",
  Country = "GB"
};

// 👇 Track entity, flush, and populate Id
db.Runners.Add(runner);
await db.SaveChangesAsync();
Console.WriteLine(runner.Id);
```

  </template>
</CodeSplitter>

The examples demonstrate writes; the current Python API focuses on reading the seeded race data. SQLAlchemy may expire attributes on commit, so `refresh` makes the post-commit read explicit while the session is open. Database-generated values and transaction behavior depend on the provider.

A failed flush requires a rollback before reusing the session. A context manager closes the session, but closing it is not a substitute for deciding where a transaction should commit or roll back. Keep that boundary visible in the service handling the request.

## Unit of Work and Lifetimes

The Python API supplies a session through a FastAPI dependency. It opens the session for a request and closes it after the handler finishes. The C# repository receives its context through dependency injection.

<CodeSplitter>
  <template #left>

```python
from collections.abc import Iterator

def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session
```

  </template>
  <template #right>

```csharp
public class ResultsRepository(Database db) {
  // db is provided by dependency injection.
}
```

  </template>
</CodeSplitter>

Neither `Session` nor `DbContext` is a shared concurrent work queue. Use a separate instance for each concurrent unit of work. Long-lived tracked objects can hold stale values and grow memory use; scope a context or session to the operation that owns it.

Transactions also define consistency. If several writes must succeed together, commit them in one transaction and handle failures. If an operation crosses services, a local database transaction cannot make remote side effects atomic.

## Typed Queries

SQLAlchemy's `select` builds a SQL expression. EF Core's LINQ query is translated by the provider when it is executed. Both examples filter by email and fetch a runner.

<CodeSplitter>
  <template #left>

```python{3-6}
from sqlalchemy import select

stmt = select(Runner).where(
    Runner.email == email
)
runner = session.scalars(stmt).one()
```

  </template>
  <template #right>

```csharp{1-2}
var runner = await db.Runners
  .FirstAsync(r => r.Email == email);
```

  </template>
</CodeSplitter>

These terminal operations have different semantics: SQLAlchemy's `one()` fails on zero *or multiple* rows, while `FirstAsync()` fails on zero and returns the first of multiple rows. If uniqueness is part of the contract, enforce it with a unique index and choose matching terminal operations.

The sample's email index is not unique, so in a real app where email is an identity you should add `unique=True` (SQLAlchemy) or `[Index(nameof(Email), IsUnique = true)]` (EF Core).

### Composable Dynamic Queries

Add filters only when the caller supplies them. This example adds an illustrative `years_of_experience` property to `Runner`. A stable secondary sort makes pagination predictable when names match.

<CodeSplitter>
  <template #left>

```python{2,5-7,10-12}
# 👇 Build a SQLAlchemy Select expression
stmt = select(Runner)

if country is not None:
    stmt = stmt.where(
        Runner.country == country
    )

if min_yoe is not None:
    stmt = stmt.where(
        Runner.years_of_experience >= min_yoe
    )

# 👇 Stable secondary sort + pagination
stmt = stmt.order_by(Runner.name, Runner.id)
stmt = stmt.limit(limit).offset(offset)
runners = session.scalars(stmt).all()
```

  </template>
  <template #right>

```csharp{2,5-6,10-11}
// 👇 Expression tree builds SQL lazily
IQueryable<Runner> query = db.Runners;

if (country is not null) {
  query = query.Where(
    r => r.Country == country);
}

if (minYoe is not null) {
  query = query.Where(
    r => r.YearsOfExperience >= minYoe);
}

// 👇 Executes only on ToListAsync()
query = query.OrderBy(r => r.Name)
  .ThenBy(r => r.Id)
  .Skip(offset).Take(limit);
var runners = await query.ToListAsync();
```

  </template>
</CodeSplitter>

C# checks typed `IQueryable<Runner>` expressions when the project compiles: renaming `Runner.Email` breaks references to the old property in queries and projections. SQLAlchemy 2.0 offers static checking through `Mapped[...]` annotations, but requires consistent annotations and a checker such as `ty` in CI. Untyped dictionaries, dynamic `getattr`, and legacy 1.x `Query` calls can bypass or weaken those checks. Neither compiler can validate the live database schema or SQL translation.

### Project Only What You Need

Select the runner name, race name, and position across all three tables. The example defines a response DTO for the selected fields; its explicit joins use the result's foreign keys.

<CodeSplitter>
  <template #left>

```python{11-19,25-29}
from dataclasses import dataclass

@dataclass
class RunnerRaceResult:
    runner_name: str
    race_name: str
    position: int

# 👇 Explicit joins across all 3 tables
stmt = (
    select(
        Runner.name, Race.name,
        RaceResult.position,
    )
    .select_from(RaceResult)
    .join(
        Runner, RaceResult.runner_id == Runner.id
    )
    .join(Race, RaceResult.race_id == Race.id)
    .where(Runner.email == email)
    .order_by(RaceResult.position)
)

# 👇 Unpack row tuples into the typed DTO
results = [
    RunnerRaceResult(name, race, position)
    for name, race, position
    in session.execute(stmt)
]
```

  </template>
  <template #right>

```csharp{11-15}
public record RunnerRaceResult(
  string RunnerName,
  string RaceName,
  int Position
);

// 👇 Navigation joins + direct record DTO
var results = await db.Set<RaceResult>()
  .Where(rr => rr.Runner.Email == email)
  .OrderBy(rr => rr.Position)
  .Select(rr => new RunnerRaceResult(
    rr.Runner.Name,
    rr.Race.Name,
    rr.Position
  ))
  .ToListAsync();
```

  </template>
</CodeSplitter>

The C# compiler checks the record constructor arguments and entity properties together, without runtime `row[0]` indexing. The Python example unpacks each row into named values and constructs a typed dataclass. Filter and project in SQL where possible; inspect generated SQL and query plans before assuming an expression uses the expected indexes.

::: info Why EF Core + LINQ shines for CRUD (and where to watch out)
LINQ makes `IQueryable` filters and projections composable, while the C# compiler checks typed property references during refactoring. `DbContext` tracks changes as a unit of work and writes them with `SaveChangesAsync`; EF Core also provides migrations.

Compilation does not guarantee SQL translation: an unsupported expression can fail at runtime. Multiple collection `Include` calls can cause Cartesian explosion; consider `AsSplitQuery()` when appropriate and measure the extra round trips. A model can also drift from the database schema. SQLAlchemy makes the SQL expression layer explicit, and `selectinload` makes separate relationship loads visible; both stacks still need migration review and integration tests.
:::

## Load Related Data

Accessing a lazy relationship inside a loop can issue one extra query per object. The Python repository uses `selectinload` to fetch related collections in additional batched queries. EF Core uses `Include` for navigation loading.

<CodeSplitter>
  <template #left>

```python{4-7}
stmt = (
    select(Runner)
    .where(Runner.email == email)
    .options(
        selectinload(Runner.race_results),
        selectinload(Runner.races),
    )
)
runner = session.scalars(stmt).one()
```

  </template>
  <template #right>

```csharp{2-3}
var runner = await db.Runners
  .Include(r => r.RaceResults)
  .Include(r => r.Races)
  .FirstAsync(r => r.Email == email);
```

  </template>
</CodeSplitter>

These calls do not necessarily issue the same SQL. `selectinload` normally sends separate queries using parent keys. EF Core can use joins or split queries depending on configuration. Multiple collection joins can multiply rows, so inspect the SQL and measure with realistic data.

A loaded entity can also carry more data than an endpoint needs. A projection is often a better fit for a list response. Avoid serializing lazy-loaded graphs after the session has closed.

## Migrations

The Python demo calls `Base.metadata.create_all` to create tables for a fresh database. That is convenient for a sample, but it does not evolve an existing schema. Alembic tracks revisions and applies explicit upgrades. EF Core migrations serve a similar purpose.

<CodeSplitter>
  <template #left>

```shell
# After configuring Alembic's env.py:
alembic revision --autogenerate \
  -m "add runner country"
alembic upgrade head
```

  </template>
  <template #right>

```shell
dotnet ef migrations add AddRunnerCountry
dotnet ef database update
```

  </template>
</CodeSplitter>

Point Alembic's `env.py` at SQLAlchemy's `Base.metadata` before using `--autogenerate` (the companion EF project includes a checked-in migration and generated SQL script to compare).

Generated migrations are drafts. Review renames, data backfills, indexes, defaults, and destructive operations. Test both the migration and the application against a copy of realistic data before applying it to a live database.

For controlled deployments, generate and review SQL rather than letting every application instance race to update the schema at startup. Arrange a rollback or forward repair plan for the specific migration and provider.

## Raw SQL

Sometimes a provider feature, report, or carefully tuned query is easier to express in SQL. SQLAlchemy's `text` accepts bound parameters. EF Core's interpolated `FromSql` parameterizes values when used as shown.

<CodeSplitter>
  <template #left>

```python{5-7}
from sqlalchemy import text

# 👇 Named parameter binding (safe SQL)
rows = session.execute(
    text("SELECT name FROM runner "
         "WHERE email = :email"),
    {"email": email},
).all()
```

  </template>
  <template #right>

```csharp{2-5,8}
// 👇 Interpolated values become parameters
FormattableString sql = $"""
  SELECT * FROM runner
  WHERE email = {email}
  """;

var runners = await db.Runners
  .FromSql(sql).ToListAsync();
```

  </template>
</CodeSplitter>

Use bound parameters for values. Never build a query by concatenating untrusted input. SQL identifiers cannot usually be passed as ordinary parameters; choose them from a fixed allowlist when dynamic identifiers are unavoidable.

The EF example must return columns required for the mapped entity, and the actual table and column names depend on the configured naming convention. Raw SQL can tie a query to a provider, so cover it with a test against that provider.

## Tests and Provider Differences

The Python companion tests use an in-memory SQLite database with a shared connection. Run them with:

```shell
uv run pytest src/python/sqlalchemy-api
```

The C# project has database tests and uses PostgreSQL. SQLite is useful for fast tests, but it does not reproduce every PostgreSQL type, constraint, collation, or transaction behavior. The Python model's `float` distance and C# model's `decimal` are another reason not to assume identical storage or rounding.

Use a real instance of the deployment database for migration and query integration tests. Keep fast isolated tests for application logic, and inspect SQL when a query's shape or number of round trips matters.

# Demonstrates: match/case as a switch statement (no fall-through)
# Guide: docs/pages/basics/conditionals.md#match-case
# Run:   uv run python src/python/scripts/basics/conditionals/match_statement.py

x = 5

match x:
    case 0:
        print("You win a dollar!")
    case 5:
        print("You win a car!")
    case _:
        print("Play again!")

# Or-patterns replace stacked `case` labels
match x:
    case 1 | 2 | 3:
        print("Low")
    case 4 | 5 | 6:
        print("Mid")
    case _:
        print("High")

# Guards stand in for relational patterns
score = 99

match score:
    case n if n > 98:
        print("You got an A+!")
    case n if n >= 90:
        print("You got an A!")
    case _:
        print("You passed!")

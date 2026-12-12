# Demonstrates: IntFlag for bit flags
# Guide: docs/pages/basics/enums.md#use-as-flags
# Run:   uv run python src/python/scripts/basics/enums/bit_flags.py
from enum import IntFlag


class Status(IntFlag):
    DEFAULT = 0
    QUEUED = 1
    PROCESSING = 2
    COMPLETED = 4
    SUCCESS = 8
    ERROR = 16


completed_successfully = Status.COMPLETED | Status.SUCCESS

if Status.SUCCESS in completed_successfully:
    print("Completed successfully")

completed_with_error = Status.COMPLETED | Status.ERROR

if Status.ERROR in completed_with_error:
    print("Completed with error")

print(repr(completed_successfully), int(completed_successfully))
print(completed_with_error & Status.ERROR == Status.ERROR)

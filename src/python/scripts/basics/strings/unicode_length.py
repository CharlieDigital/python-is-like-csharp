# Demonstrates: len() counts code points, not UTF-16 units
# Guide: docs/pages/basics/strings.md#unicode
# Run:   uv run python src/python/scripts/basics/strings/unicode_length.py

wave = "👋"
print(len(wave))  # 1 (C# `"👋".Length` is 2)
print(len(wave.encode("utf-16-le")) // 2)  # 2 UTF-16 units
print(len(wave.encode("utf-8")))  # 4 bytes

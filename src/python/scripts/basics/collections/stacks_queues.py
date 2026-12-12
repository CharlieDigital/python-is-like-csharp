# Demonstrates: Stack (list) and queue (deque)
# Guide: docs/pages/basics/collections.md#stacks
# Run:   uv run python src/python/scripts/basics/collections/stacks_queues.py
from collections import deque

# Stack: a list works
stack: list[str] = []
stack.append("task1")
stack.append("task2")
print(stack.pop())  # task2
print(stack[-1])  # Peek: task1

# Queue: use deque, not list.pop(0)
queue: deque[str] = deque()
queue.append("task1")
queue.append("task2")
print(queue.popleft())  # task1
print(queue[0])  # Peek: task2

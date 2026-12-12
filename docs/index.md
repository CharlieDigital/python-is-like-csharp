---
# https://vitepress.dev/reference/default-theme-home-page
layout: home

hero:
  name: "Python is Like C#"
  text: "A Backend Guide"
  image:
    src: /favicon.svg
    alt: Python and C# logos
  tagline: If you already know modern, typed Python, then learning C# is easy!  This guide walks you through the similarities (and differences) between Python and C#.
  actions:
    - theme: brand
      text: Intro and Motivation
      link: /pages/intro-and-motivation
    - theme: alt
      text: Start with the Basics
      link: /pages/basics/variables
    - theme: alt
      text: Deep Dive
      link: /pages/intermediate/databases-and-orms

features:
  - title: Familiar Modern Syntax and Typing
    details: Python 3.15 with type hints, Pydantic, and ty reads a lot like C# 15.  Records, pattern matching, generics, async/await, and lambdas map almost one to one, and C# gives you the types at runtime too.
  - title: Fast and Memory-Efficient
    details: .NET is a multi-threaded runtime with no GIL.  On HttpArena, a Carter (.NET) baseline run serves about 4x the requests of FastAPI on roughly a twelfth of the memory.
  - title: Stable and Secure
    details: One SDK, one package manager, and a first-party standard library that Microsoft patches.  No wondering which of the twelve environment tools your team picked this year.
  - title: Batteries Included
    details: Web APIs, dependency injection, OpenAPI, logging, JSON, auth, and an ORM (EF Core) ship from Microsoft.  Much of what you reach for in PyPI is already in the box.
---

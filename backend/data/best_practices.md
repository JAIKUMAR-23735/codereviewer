# Python Coding Best Practices

## 1. Avoid Bare Excepts
Never use a bare `except:` clause. It catches `SystemExit` and `KeyboardInterrupt` exceptions, making it hard to interrupt a program with Ctrl-C, and can disguise other problems. If you want to catch all exceptions that signal program errors, use `except Exception:`.

## 2. Naming Conventions
- Variable and function names should be `snake_case`.
- Class names should be `CamelCase`.
- Constants should be `UPPER_SNAKE_CASE`.

## 3. List Comprehensions
Use list comprehensions when possible for simple filtering and mapping, as they are often more readable and faster than standard `for` loops.
However, avoid overly complex list comprehensions that span multiple lines; use a normal loop in those cases.

## 4. Docstrings
Every module, class, and public function should have a docstring explaining its purpose, arguments, and return types.

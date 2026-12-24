# Changelog

This project follows [Semantic Versioning](https://semver.org/).

## 0.1.0 - 2026-12-24

- **Breaking:** requires Python 3.12 or newer, and uv instead of Pipenv.
- Moves to Flask 3 and PyMongo 4. Flask-PyMongo, which was imported but not used, is gone.
- Adds tests for the routes.
- Text searches pass the caller's words to MongoDB as data instead of evaluating them.

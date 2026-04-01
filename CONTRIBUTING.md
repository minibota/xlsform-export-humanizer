# Contributing

## Development Setup

1. Create and activate a virtual environment.
2. Install runtime and development dependencies:

```bash
pip install -r requirements.txt
pip install -e ".[dev]"
```

## Project Standards

- Preserve human-readable output behavior for sharing.
- Do not expose sensitive fields such as `KEY` or `deviceid`.
- Do not reintroduce internal question IDs into outputs meant for sharing.
- Avoid survey-specific hardcoding.
- Add or update tests for behavior changes.

## Running Checks

Run the test suite before opening a pull request:

```bash
pytest
```

## Pull Requests

- Keep changes focused.
- Document user-visible behavior changes in `README.md` when relevant.
- Include tests for bug fixes and new functionality when feasible.

# Contributing Guide

Thanks for contributing to `Realmonitoring`.

## Development Setup

```zsh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Local Checks (required before commit)

```zsh
PYTHONPATH=src .venv/bin/python -m pytest -q
PYTHONPATH=src .venv/bin/python -m realmonitoring.main
```

## Coding Guidelines

- Keep modules small and focused.
- Reuse shared mappers in `transforms.py`.
- Keep transport contracts in `contracts.py`.
- Add tests for new public behavior (happy path + one edge case).
- Avoid unrelated refactors in feature commits.

## Commit Style

Use clear, scoped messages. Examples:

- `feat(api): add transaction scoring endpoint`
- `refactor(core): extract shared payload transforms`
- `docs: add architecture and contribution guides`

## Pull Request Checklist

- [ ] Tests pass locally
- [ ] Docs updated (`README.md`, architecture notes if needed)
- [ ] New behavior covered by tests
- [ ] No unrelated file churn

## Security Notes

- Never commit secrets, credentials, or private keys.
- Use environment variables for runtime configuration.
- Sanitize external payloads before conversion.

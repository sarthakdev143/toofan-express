# Contributing to Toofan Express

## Branch Strategy

We follow a simplified Git Flow:

- `main` — production-ready code only
- `develop` — integration branch
- `feature/*`, `fix/*`, `chore/*`, `refactor/*` — short-lived branches off `develop`

**Never commit directly to `main` or `develop`.**

## Commit Convention

Conventional Commits:

```
<type>(<scope>): <short summary>

[optional body]
```

Types: `feat`, `fix`, `chore`, `refactor`, `docs`, `style`, `test`, `perf`

- Summary ≤72 chars, imperative mood, no trailing period
- One logical change per commit

## Pull Request Workflow

1. Branch off `develop`: `git checkout -b feature/my-feature`
2. Make atomic commits
3. Push and open a PR against `develop`
4. Require 1 approval + green CI
5. Squash-merge or rebase-merge (maintainer's choice)
6. Delete the branch after merge

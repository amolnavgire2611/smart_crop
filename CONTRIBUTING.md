# Contributing to Smart Crop

Thank you for considering a contribution to **Smart Crop Disease Detection & Smart Farming Platform**! We welcome bug reports, feature ideas, documentation improvements, and code contributions.

## Table of Contents
- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How to Contribute](#how-to-contribute)
- [Pull Request Process](#pull-request-process)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Community](#community)

## Code of Conduct
This project follows a [Contributor Covenant](CODE_OF_CONDUCT.md). By participating you agree to abide by its terms.

## Getting Started

### Prerequisites
- Python 3.12+
- Node.js 18+ and npm
- (Production) PostgreSQL + Redis

### Backend setup
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit SECRET_KEY and DATABASE_URL in .env
uvicorn app.main:app --reload --port 8000
```

### Frontend setup
```bash
cd frontend
npm install
npm run dev -- --port 5173
```

### Docker (all-in-one)
```bash
docker compose up --build
```
Backend: http://localhost:8000 · Frontend: http://localhost:5173

## How to Contribute
1. **Fork** the repository and clone your fork.
2. Create a feature branch: `git checkout -b feature/your-feature-name`.
3. Make your changes. Keep commits small and focused.
4. Add or update tests where applicable.
5. Run the test suite and linters.
6. Push to your fork and open a pull request against `main`.

### Suggested branch prefixes
- `feat/` — new feature
- `fix/` — bug fix
- `docs/` — documentation only
- `refactor/` — code refactor
- `test/` — adding or fixing tests
- `chore/` — maintenance tasks

## Pull Request Process
1. Ensure your branch is up to date with `main`.
2. Open a PR with a clear title and description.
3. Link any related issue using `Fixes #issue` or `Closes #issue`.
4. A maintainer will review. Be prepared to address review comments.
5. Once approved, a maintainer will merge your PR.

Please do **not** commit secrets (`.env`, API keys, credentials). See `.env.example` for the expected variables.

## Coding Standards
- **Backend (Python):** Follow PEP 8. Use type hints where practical. Keep route handlers thin; put business logic in service/model modules.
- **Frontend (React):** Use functional components + hooks. Prefer Tailwind CSS for styling. Validate inputs with Zod schemas.
- **Commit messages:** Use imperative mood, e.g. "Add detection history endpoint" (not "Added ...").

## Testing
Backend tests live in `backend/tests/`.
```bash
cd backend
source venv/bin/activate
python -m pytest tests/ -v
```

Frontend and AI accuracy tests are pending (see `docs/FEATURES_CHECKLIST.md`).

## Community
- Questions, ideas, and bugs: open a GitHub Issue.
- Security concerns: see [SECURITY.md](SECURITY.md) — do **not** disclose vulnerabilities in public issues.

Thank you for helping make Smart Crop better for farmers!
# SWE 4538 — Lab 03: CivicFix

JWT Authentication and Authorization

## 1. Before the lab

Use Python 3.10 or newer and a running Docker installation. Extract this folder and open a terminal inside it. Use a fresh project; no Lab 02 files are needed.

Create a virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell, activate it with:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Windows Command Prompt, use `.venv\Scripts\activate.bat`. On Linux/macOS, use `source .venv/bin/activate` (use `python3` to create the environment if necessary).

Install the supplied dependencies:

```bash
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` (including the leading dot). On PowerShell use `Copy-Item .env.example .env`, on Command Prompt use `copy .env.example .env`, and on Linux/macOS use `cp .env.example .env`.

Edit `.env`:

- Replace `replace_me` in `POSTGRES_PASSWORD` and in `DATABASE_URL` with the same local password (letters and digits only for this example).
- Keep `DEFAULT_ROLE=resident`.
- Generate your own JWT secret using the command below and replace the `JWT_SECRET` placeholder with the result. Do not put the generated secret in `.env.example`.

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Start PostgreSQL:

```bash
docker compose up -d
docker compose exec db pg_isready -U lab03_user -d lab03
```

Repeat the readiness check until it accepts connections. If startup fails, run `docker compose logs db`. Use only one project on port 5433 at a time; if you change the host port, update both `docker-compose.yml` and `DATABASE_URL`. Use `docker compose down` to stop the database while preserving records. Do not use `docker compose down -v` unless you intend to erase them.

## 2. During the lab

The files `requirements.txt`, `docker-compose.yml`, `.env.example`, `.gitignore`, `database.py`, `models.py` and `schemas.py` are already supplied. You do not need to retype them in Part B of the common guide. The supplied model and schemas cover the common authentication tasks only.

1. Follow Parts A–F of the common guide. Create `auth.py` and `main.py` in Parts C and D.
2. After creating both files, start the server with `fastapi dev main.py` and open http://127.0.0.1:8000/docs to test registration, login and `/me`.
3. Continue with the CivicFix handout. Append the project-specific models and schemas in Task A1; do not replace the existing authentication definitions.
4. Complete the guided routes and three independent routes, then fill in the test table below.

## 3. Test accounts

Register these accounts locally through Swagger. The instructor will guide the database role changes in Task A2 of the project handout. Do not implement a public role-promotion route. Use only local test passwords and do not record them here.

| Email | Final test role |
|---|---|
| alice@example.com | Resident A |
| bob@example.com | Resident B |
| priv1@example.com | Staff |

## 4. Project test results (complete during the lab)

| Test | Expected HTTP status | Actual HTTP status |
|---|---:|---:|
| Resident A reports an issue (Task A3) | 201 | |
| Resident A edits their issue | 200 | |
| Resident B attempts to edit A's issue | 403 | |
| Resident attempts to change issue status | 403 | |
| Staff changes the issue status | 200 | |
| Logged-in user adds a comment | 201 | |

## 5. Submission

Submit the completed `main.py`, `auth.py`, `models.py`, `schemas.py`, `database.py`, `docker-compose.yml`, `requirements.txt`, `.env.example`, `.gitignore` and this README with your actual test results. Demonstrate your routes in Swagger.

Do not submit `.env`, `.venv`, passwords, JWT tokens or database backups. No frontend is required.

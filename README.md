# Student Management

FastAPI-based student management API with PostgreSQL, SQLAlchemy, and Alembic.

## Requirements

- Python 3.13+
- Docker and Docker Compose
- `uv`

## Setup

1. Start PostgreSQL.

	```bash
	docker compose up -d
	```

2. Create and activate a virtual environment.

	```bash
	python -m venv .venv
	.\.venv\Scripts\activate
	```

3. Install the project dependencies.

	```bash
	uv sync
	```

4. Create your environment file.

	Copy `.env.example` to `.env` and set the values as needed.

	```env
	JWT_SECRET=your-secret-key
	DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/demo
	```

## Run the app

Start the API server with FastAPI's development server:

```bash
uv run fastapi dev main.py
```

The app will be available at `http://127.0.0.1:8000`.

## Database

On startup, the application creates the database tables defined in `src/db.py`.

If you want to use Alembic for schema changes, run:

```bash
alembic upgrade head
```

## API docs

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`


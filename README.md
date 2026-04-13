# Filename Management System (Flask)

Production-ready Flask web application for reserving unique filenames following this convention:

`RC + MODULE + TYPE + NUMBER`

Example: `RCFATA01`

## Features

- Flask project structure with app factory
- Flask-SQLAlchemy model for filename reservations
- 29 module options and 5 type options (as requested)
- Auto-calculation of next sequential number (`01` to `99`)
- AJAX endpoint for dynamic preview without full page reload
- Concurrency-safe reservation flow with transaction handling
  - PostgreSQL advisory transaction lock per `module:type`
  - Database uniqueness constraints to prevent duplicates
- Bootstrap responsive UI
- Gunicorn configuration for production

## Project Structure

```text
filename_manager/
├── app/
│   ├── __init__.py
│   ├── constants.py
│   ├── extensions.py
│   ├── models.py
│   ├── routes/
│   │   └── main.py
│   ├── services.py
│   ├── static/
│   │   ├── css/styles.css
│   │   └── js/app.js
│   └── templates/
│       ├── base.html
│       └── index.html
├── scripts/
│   └── init_db.py
├── .env.example
├── config.py
├── gunicorn.conf.py
├── requirements.txt
├── run.py
└── wsgi.py
```

## Database Schema

Table: `file_names`

- `NAME` (PK): full reserved filename (e.g., `RCFATA01`)
- `MODULE`: 3-char module code
- `TYPE`: 1-char type code
- `NUMBER`: 2-char number (`01`...`99`)
- `AUTHOR`: programmer name
- `SELECTION_DATE`: reservation timestamp (UTC)

Indexes and constraints:

- Index on `(MODULE, TYPE)`
- Index on `SELECTION_DATE`
- Unique constraint on `(MODULE, TYPE, NUMBER)`

## Setup (Local/Internal Infrastructure)

1. **Create virtual environment**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Configure environment variables**

```bash
cp .env.example .env
# Edit .env with your PostgreSQL credentials
```

Example `DATABASE_URL`:

```env
DATABASE_URL=postgresql://user:password@db-host:5432/filename_manager
```

4. **Initialize database**

```bash
python scripts/init_db.py
```

5. **Run development server**

```bash
export FLASK_ENV=development
python run.py
```

Application will be available on:

`http://127.0.0.1:5000`

## Production Deployment (Gunicorn)

```bash
export FLASK_ENV=production
gunicorn -c gunicorn.conf.py wsgi:app
```

For systemd/nginx-based deployments, keep `gunicorn` behind your internal reverse proxy.

## API Endpoints

- `GET /api/next-number?module=FAT&type=a`
  - Response: next available number and filename preview
- `POST /api/reserve`
  - JSON body:

```json
{
  "module": "FAT",
  "type": "a",
  "author": "Programmer Name"
}
```

## Notes on Concurrency

- For PostgreSQL, the app uses `pg_advisory_xact_lock(hashtext(module:type))` inside reservation transaction scope.
- This serializes reservations for the same module/type pair and prevents duplicate number assignment during concurrent requests.
- Unique constraints provide an additional integrity layer.

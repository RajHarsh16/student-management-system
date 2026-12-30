# Student Management System

A local Flask and SQLite student-account prototype, implemented from the Cloud-Based Student Management System report. This repository is a reference implementation based on the report. It does not include a deployed cloud service or student/course record management.

## Features

- Account registration with hashed passwords and unique email addresses
- Login, protected dashboard and sign-out
- Parameterized database queries and CSRF checks on forms
- Automated tests for the main account flow

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export FLASK_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
python app.py
```

Open http://127.0.0.1:5000. Register a demo account, sign in and sign out. The local database is created in `instance/` on first start.

## Tests

```bash
python -m unittest -v
```

## Future work

Add student and course records, role-based access, recovery flows, rate limiting and an audit trail. Cloud hosting and a managed database would require separate deployment and configuration. Use HTTPS and secure cookies before any production deployment.

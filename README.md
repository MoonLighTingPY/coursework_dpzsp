# How to run

Used python 3.12

```sh
python -m venv .venv
.venv\Scripts\activate        # Windows (macOS/Linux: source .venv/bin/activate)
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py demo
python manage.py runserver
```

Open http://127.0.0.1:8000/ and sign in:

| Role | Username | Password |
| --- | --- | --- |
| Employee | anna | demo-staff |
| HR | admin | demo-admin |

Submit a request as Anna. Sign out, sign in as HR, select Review, change the status and save.

Run `demo` only once on an empty database. For later starts, activate the environment and run `python manage.py runserver`. Tests: `python manage.py test`.

The REST API is at `/api/`. HR reports: `/api/reports/headcount/`, `/api/reports/payroll/`, `/api/reports/absences/`.

Use sample data only. Debug mode and shared demo credentials are for local use.
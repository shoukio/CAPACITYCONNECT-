# Capacity Connect

Enterprise digital capacity building and learning management portal built with Django 5, SQLite, Bootstrap Icons, and Chart-ready server-rendered templates.

## Run locally

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Demo accounts

| Role | Username | Password |
|---|---|---|
| Administrator | `admin` | `Admin@123` |
| Trainer | `trainer1` | `Trainer@123` |
| Employee | `employee1` | `Employee@123` |

Demo accounts are for local development only.

## Main modules

- Role-based administrator, trainer, and employee dashboards
- Employee and course CRUD
- Django admin management for employee accounts, departments, courses, modules, lessons, and learning materials
- Fourteen seeded courses with structured, three-module syllabi
- Enrollment and lesson progress
- Multiple-choice assessments and saved attempts
- Competency records and rule-based course recommendations
- Learning assistant for course discovery, enrollment, progress, assessments, and certificates
- Knowledge articles and bookmarks
- Notifications and announcements
- PDF certificates
- Reports and live database analytics

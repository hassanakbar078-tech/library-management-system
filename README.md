# Library Management System

A Flask + SQLite library management system with professional UI, admin and student dashboards, and CRUD features.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python init_db.py
python seed_data.py
python app.py
```

## Demo Credentials

**Admin Login:**
- Username: `admin`
- Password: `Admin@123`

**Librarian Login:**
- Username: `librarian`
- Password: `Lib@123`

**Student Login:**
- Email: `ayesha@example.com`
- Password: `Student@123`

## Routes

- Admin login: `/login/admin`
- Student login: `/login/student`
- Admin dashboard: `/admin`
- Student dashboard: `/student`

# Library Management System

A professional Flask + SQLite library management system with admin and student dashboards, plus modern UI.

## Important: Run with Flask

Do **not** open `templates/*.html` directly in the browser. Always run the Flask app so the templates render correctly:

```bash
python init_db.py
python seed_data.py
python app.py
```

Then open: `http://127.0.0.1:5000/`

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

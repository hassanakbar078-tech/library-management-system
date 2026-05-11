from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = "super-secret-key"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "library.db")


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get("role") not in {"Admin", "Librarian"}:
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return wrapper


def student_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get("role") != "Student":
            return redirect(url_for("student_login"))
        return f(*args, **kwargs)
    return wrapper


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/login/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        conn = get_db()
        user = conn.execute("SELECT * FROM staff WHERE Username=?", (username,)).fetchone()
        conn.close()
        if user and check_password_hash(user["Password"], password):
            session.clear()
            session["user"] = username
            session["role"] = user["Role"]
            return redirect(url_for("admin_dashboard"))
        return render_template("login_admin.html", error="Invalid admin credentials")
    return render_template("login_admin.html")


@app.route("/login/student", methods=["GET", "POST"])
def student_login():
    if request.method == "POST":
        email = request.form["email"].strip()
        password = request.form["password"]
        conn = get_db()
        user = conn.execute("SELECT * FROM members WHERE Email=?", (email,)).fetchone()
        conn.close()
        if user and check_password_hash(user["Password"], password):
            session.clear()
            session["user"] = user["Name"]
            session["role"] = "Student"
            session["member_id"] = user["MemberID"]
            return redirect(url_for("student_dashboard"))
        return render_template("login_student.html", error="Invalid student credentials")
    return render_template("login_student.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/admin")
@admin_required
def admin_dashboard():
    return render_template("admin_dashboard.html")


@app.route("/student")
@student_required
def student_dashboard():
    return render_template("student_dashboard.html")


# ---------------- ADMIN: MEMBERS ----------------
@app.route("/admin/members")
@admin_required
def members():
    q = request.args.get("q", "")
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM members WHERE Name LIKE ? OR Email LIKE ? OR Phone LIKE ?",
        (f"%{q}%", f"%{q}%", f"%{q}%")
    ).fetchall()
    conn.close()
    return render_template("members.html", rows=rows, q=q)


@app.route("/admin/members/add", methods=["POST"])
@admin_required
def add_member():
    data = request.form
    password = generate_password_hash(data["password"])
    conn = get_db()
    conn.execute(
        "INSERT INTO members (Name, Class, Section, Phone, Email, Password) VALUES (?,?,?,?,?,?)",
        (data["name"], data["class"], data["section"], data["phone"], data["email"], password)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("members"))


@app.route("/admin/members/edit/<int:member_id>")
@admin_required
def edit_member(member_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM members WHERE MemberID=?", (member_id,)).fetchone()
    conn.close()
    return render_template("members_edit.html", row=row)


@app.route("/admin/members/update/<int:member_id>", methods=["POST"])
@admin_required
def update_member(member_id):
    data = request.form
    conn = get_db()
    if data["password"]:
        password = generate_password_hash(data["password"])
        conn.execute(
            "UPDATE members SET Name=?, Class=?, Section=?, Phone=?, Email=?, Password=? WHERE MemberID=?",
            (data["name"], data["class"], data["section"], data["phone"], data["email"], password, member_id)
        )
    else:
        conn.execute(
            "UPDATE members SET Name=?, Class=?, Section=?, Phone=?, Email=? WHERE MemberID=?",
            (data["name"], data["class"], data["section"], data["phone"], data["email"], member_id)
        )
    conn.commit()
    conn.close()
    return redirect(url_for("members"))


@app.route("/admin/members/delete/<int:member_id>")
@admin_required
def delete_member(member_id):
    conn = get_db()
    conn.execute("DELETE FROM members WHERE MemberID=?", (member_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("members"))


# ---------------- ADMIN: BOOKS ----------------
@app.route("/admin/books")
@admin_required
def books():
    q = request.args.get("q", "")
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM books WHERE Title LIKE ? OR Author LIKE ? OR ISBN LIKE ?",
        (f"%{q}%", f"%{q}%", f"%{q}%")
    ).fetchall()
    conn.close()
    return render_template("books.html", rows=rows, q=q)


@app.route("/admin/books/add", methods=["POST"])
@admin_required
def add_book():
    data = request.form
    conn = get_db()
    conn.execute(
        """INSERT INTO books (Title, Author, PublicationYear, ISBN, SupplierID, Quantity)
           VALUES (?,?,?,?,?,?)""",
        (data["title"], data["author"], data["year"], data["isbn"], data["supplier"], data["quantity"])
    )
    conn.commit()
    conn.close()
    return redirect(url_for("books"))


@app.route("/admin/books/edit/<int:book_id>")
@admin_required
def edit_book(book_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM books WHERE BookID=?", (book_id,)).fetchone()
    conn.close()
    return render_template("books_edit.html", row=row)


@app.route("/admin/books/update/<int:book_id>", methods=["POST"])
@admin_required
def update_book(book_id):
    data = request.form
    conn = get_db()
    conn.execute(
        """UPDATE books SET Title=?, Author=?, PublicationYear=?, ISBN=?, SupplierID=?, Quantity=?
           WHERE BookID=?""",
        (data["title"], data["author"], data["year"], data["isbn"], data["supplier"], data["quantity"], book_id)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("books"))


@app.route("/admin/books/delete/<int:book_id>")
@admin_required
def delete_book(book_id):
    conn = get_db()
    conn.execute("DELETE FROM books WHERE BookID=?", (book_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("books"))


# ---------------- ADMIN: ISSUED BOOKS ----------------
@app.route("/admin/issued")
@admin_required
def issued_books():
    q = request.args.get("q", "")
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM issued_books WHERE Status LIKE ? OR BookID LIKE ? OR MemberID LIKE ?",
        (f"%{q}%", f"%{q}%", f"%{q}%")
    ).fetchall()
    conn.close()
    return render_template("issued_books.html", rows=rows, q=q)


@app.route("/admin/issued/add", methods=["POST"])
@admin_required
def add_issue():
    data = request.form
    conn = get_db()
    conn.execute(
        """INSERT INTO issued_books (BookID, MemberID, IssueDate, DueDate, ReturnDate, Status)
           VALUES (?,?,?,?,?,?)""",
        (data["book_id"], data["member_id"], data["issue_date"], data["due_date"], data["return_date"], data["status"])
    )
    conn.commit()
    conn.close()
    return redirect(url_for("issued_books"))


@app.route("/admin/issued/edit/<int:issue_id>")
@admin_required
def edit_issue(issue_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM issued_books WHERE IssueID=?", (issue_id,)).fetchone()
    conn.close()
    return render_template("issued_books_edit.html", row=row)


@app.route("/admin/issued/update/<int:issue_id>", methods=["POST"])
@admin_required
def update_issue(issue_id):
    data = request.form
    conn = get_db()
    conn.execute(
        """UPDATE issued_books SET BookID=?, MemberID=?, IssueDate=?, DueDate=?, ReturnDate=?, Status=?
           WHERE IssueID=?""",
        (data["book_id"], data["member_id"], data["issue_date"], data["due_date"], data["return_date"], data["status"], issue_id)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("issued_books"))


@app.route("/admin/issued/delete/<int:issue_id>")
@admin_required
def delete_issue(issue_id):
    conn = get_db()
    conn.execute("DELETE FROM issued_books WHERE IssueID=?", (issue_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("issued_books"))


# ---------------- ADMIN: SUPPLIERS ----------------
@app.route("/admin/suppliers")
@admin_required
def suppliers():
    q = request.args.get("q", "")
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM suppliers WHERE SupplierName LIKE ? OR ContactPerson LIKE ? OR Phone LIKE ?",
        (f"%{q}%", f"%{q}%", f"%{q}%")
    ).fetchall()
    conn.close()
    return render_template("suppliers.html", rows=rows, q=q)


@app.route("/admin/suppliers/add", methods=["POST"])
@admin_required
def add_supplier():
    data = request.form
    conn = get_db()
    conn.execute(
        "INSERT INTO suppliers (SupplierName, ContactPerson, Phone, Address) VALUES (?,?,?,?)",
        (data["name"], data["contact"], data["phone"], data["address"])
    )
    conn.commit()
    conn.close()
    return redirect(url_for("suppliers"))


@app.route("/admin/suppliers/edit/<int:supplier_id>")
@admin_required
def edit_supplier(supplier_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM suppliers WHERE SupplierID=?", (supplier_id,)).fetchone()
    conn.close()
    return render_template("suppliers_edit.html", row=row)


@app.route("/admin/suppliers/update/<int:supplier_id>", methods=["POST"])
@admin_required
def update_supplier(supplier_id):
    data = request.form
    conn = get_db()
    conn.execute(
        """UPDATE suppliers SET SupplierName=?, ContactPerson=?, Phone=?, Address=?
           WHERE SupplierID=?""",
        (data["name"], data["contact"], data["phone"], data["address"], supplier_id)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("suppliers"))


@app.route("/admin/suppliers/delete/<int:supplier_id>")
@admin_required
def delete_supplier(supplier_id):
    conn = get_db()
    conn.execute("DELETE FROM suppliers WHERE SupplierID=?", (supplier_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("suppliers"))


# ---------------- ADMIN: STAFF ----------------
@app.route("/admin/staff")
@admin_required
def staff():
    q = request.args.get("q", "")
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM staff WHERE Username LIKE ? OR Role LIKE ?",
        (f"%{q}%", f"%{q}%")
    ).fetchall()
    conn.close()
    return render_template("staff.html", rows=rows, q=q)


@app.route("/admin/staff/add", methods=["POST"])
@admin_required
def add_staff():
    data = request.form
    password = generate_password_hash(data["password"])
    conn = get_db()
    conn.execute(
        "INSERT INTO staff (Username, Password, Role) VALUES (?,?,?)",
        (data["username"], password, data["role"])
    )
    conn.commit()
    conn.close()
    return redirect(url_for("staff"))


@app.route("/admin/staff/edit/<int:staff_id>")
@admin_required
def edit_staff(staff_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM staff WHERE StaffID=?", (staff_id,)).fetchone()
    conn.close()
    return render_template("staff_edit.html", row=row)


@app.route("/admin/staff/update/<int:staff_id>", methods=["POST"])
@admin_required
def update_staff(staff_id):
    data = request.form
    conn = get_db()
    if data["password"]:
        password = generate_password_hash(data["password"])
        conn.execute(
            "UPDATE staff SET Username=?, Password=?, Role=? WHERE StaffID=?",
            (data["username"], password, data["role"], staff_id)
        )
    else:
        conn.execute(
            "UPDATE staff SET Username=?, Role=? WHERE StaffID=?",
            (data["username"], data["role"], staff_id)
        )
    conn.commit()
    conn.close()
    return redirect(url_for("staff"))


@app.route("/admin/staff/delete/<int:staff_id>")
@admin_required
def delete_staff(staff_id):
    conn = get_db()
    conn.execute("DELETE FROM staff WHERE StaffID=?", (staff_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("staff"))


# ---------------- ADMIN: FINES ----------------
@app.route("/admin/fines")
@admin_required
def fines():
    q = request.args.get("q", "")
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM fines WHERE IssueID LIKE ? OR PaymentStatus LIKE ?",
        (f"%{q}%", f"%{q}%")
    ).fetchall()
    conn.close()
    return render_template("fines.html", rows=rows, q=q)


@app.route("/admin/fines/add", methods=["POST"])
@admin_required
def add_fine():
    data = request.form
    conn = get_db()
    conn.execute(
        "INSERT INTO fines (IssueID, Amount, FineDate, PaymentStatus) VALUES (?,?,?,?)",
        (data["issue_id"], data["amount"], data["fine_date"], data["status"])
    )
    conn.commit()
    conn.close()
    return redirect(url_for("fines"))


@app.route("/admin/fines/edit/<int:fine_id>")
@admin_required
def edit_fine(fine_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM fines WHERE FineID=?", (fine_id,)).fetchone()
    conn.close()
    return render_template("fines_edit.html", row=row)


@app.route("/admin/fines/update/<int:fine_id>", methods=["POST"])
@admin_required
def update_fine(fine_id):
    data = request.form
    conn = get_db()
    conn.execute(
        "UPDATE fines SET IssueID=?, Amount=?, FineDate=?, PaymentStatus=? WHERE FineID=?",
        (data["issue_id"], data["amount"], data["fine_date"], data["status"], fine_id)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("fines"))


@app.route("/admin/fines/delete/<int:fine_id>")
@admin_required
def delete_fine(fine_id):
    conn = get_db()
    conn.execute("DELETE FROM fines WHERE FineID=?", (fine_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("fines"))


# ---------------- ADMIN: RESERVATIONS ----------------
@app.route("/admin/reservations")
@admin_required
def reservations():
    q = request.args.get("q", "")
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM reservations WHERE BookID LIKE ? OR MemberID LIKE ?",
        (f"%{q}%", f"%{q}%")
    ).fetchall()
    conn.close()
    return render_template("reservations.html", rows=rows, q=q)


@app.route("/admin/reservations/add", methods=["POST"])
@admin_required
def add_reservation():
    data = request.form
    conn = get_db()
    conn.execute(
        "INSERT INTO reservations (BookID, MemberID, ReservationDate) VALUES (?,?,?)",
        (data["book_id"], data["member_id"], data["res_date"])
    )
    conn.commit()
    conn.close()
    return redirect(url_for("reservations"))


@app.route("/admin/reservations/edit/<int:reservation_id>")
@admin_required
def edit_reservation(reservation_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM reservations WHERE ReservationID=?", (reservation_id,)).fetchone()
    conn.close()
    return render_template("reservations_edit.html", row=row)


@app.route("/admin/reservations/update/<int:reservation_id>", methods=["POST"])
@admin_required
def update_reservation(reservation_id):
    data = request.form
    conn = get_db()
    conn.execute(
        "UPDATE reservations SET BookID=?, MemberID=?, ReservationDate=? WHERE ReservationID=?",
        (data["book_id"], data["member_id"], data["res_date"], reservation_id)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("reservations"))


@app.route("/admin/reservations/delete/<int:reservation_id>")
@admin_required
def delete_reservation(reservation_id):
    conn = get_db()
    conn.execute("DELETE FROM reservations WHERE ReservationID=?", (reservation_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("reservations"))


# ---------------- STUDENT: BOOKS + RESERVATIONS ----------------
@app.route("/student/books")
@student_required
def student_books():
    q = request.args.get("q", "")
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM books WHERE Title LIKE ? OR Author LIKE ? OR ISBN LIKE ?",
        (f"%{q}%", f"%{q}%", f"%{q}%")
    ).fetchall()
    conn.close()
    return render_template("student_books.html", rows=rows, q=q)


@app.route("/student/reservations")
@student_required
def student_reservations():
    member_id = session.get("member_id")
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM reservations WHERE MemberID=? ORDER BY ReservationDate DESC",
        (member_id,)
    ).fetchall()
    conn.close()
    return render_template("student_reservations.html", rows=rows)


@app.route("/student/reserve", methods=["POST"])
@student_required
def student_reserve():
    book_id = request.form["book_id"]
    member_id = session.get("member_id")
    conn = get_db()
    conn.execute(
        "INSERT INTO reservations (BookID, MemberID, ReservationDate) VALUES (?,?,DATE('now'))",
        (book_id, member_id)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("student_reservations"))


if __name__ == "__main__":
    app.run(debug=True)

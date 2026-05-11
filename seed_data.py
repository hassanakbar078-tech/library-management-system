from werkzeug.security import generate_password_hash
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "library.db")


def seed():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    admin_password = generate_password_hash("Admin@123")
    librarian_password = generate_password_hash("Lib@123")
    student_password = generate_password_hash("Student@123")

    conn.execute("INSERT INTO staff (Username, Password, Role) VALUES (?,?,?)", ("admin", admin_password, "Admin"))
    conn.execute("INSERT INTO staff (Username, Password, Role) VALUES (?,?,?)", ("librarian", librarian_password, "Librarian"))

    conn.execute(
        "INSERT INTO members (Name, Class, Section, Phone, Email, Password) VALUES (?,?,?,?,?,?)",
        ("Ayesha Khan", "BSCS", "A", "03001234567", "ayesha@example.com", student_password)
    )
    conn.execute(
        "INSERT INTO members (Name, Class, Section, Phone, Email, Password) VALUES (?,?,?,?,?,?)",
        ("Ali Raza", "BSIT", "B", "03007654321", "ali@example.com", student_password)
    )

    conn.execute(
        "INSERT INTO members (Name, Class, Section, Phone, Email, Password) VALUES (?,?,?,?,?,?)",
        ("Hassan Ali", "BSCS", "A", "03001198000", "hassanali1198@gmail.com", generate_password_hash("Hassanali@6151198"))
    )
    conn.execute(
        "INSERT INTO members (Name, Class, Section, Phone, Email, Password) VALUES (?,?,?,?,?,?)",
        ("Ahsan Iqbal", "BSCS", "B", "03050535000", "ahsaniqbal0535@gmail.com", generate_password_hash("Ahsaniqbal@0535"))
    )
    conn.execute(
        "INSERT INTO members (Name, Class, Section, Phone, Email, Password) VALUES (?,?,?,?,?,?)",
        ("Umer Akram", "BSIT", "A", "03002195000", "umer2195.com", generate_password_hash("Umerakram@2195"))
    )
    conn.execute(
        "INSERT INTO members (Name, Class, Section, Phone, Email, Password) VALUES (?,?,?,?,?,?)",
        ("Khadilah", "BSCS", "C", "03001740000", "khadijah0174@gmail.com", generate_password_hash("Khadijah@0174"))
    )

    conn.execute(
        "INSERT INTO suppliers (SupplierName, ContactPerson, Phone, Address) VALUES (?,?,?,?)",
        ("City Books", "Hassan Ali", "021-555-0101", "Karachi")
    )
    conn.execute(
        "INSERT INTO suppliers (SupplierName, ContactPerson, Phone, Address) VALUES (?,?,?,?)",
        ("Global Texts", "Sara Noor", "042-555-0202", "Lahore")
    )

    conn.execute(
        "INSERT INTO books (Title, Author, PublicationYear, ISBN, SupplierID, Quantity) VALUES (?,?,?,?,?,?)",
        ("Python Fundamentals", "Mark Lutz", 2023, "978-0-123456-47-2", 1, 8)
    )
    conn.execute(
        "INSERT INTO books (Title, Author, PublicationYear, ISBN, SupplierID, Quantity) VALUES (?,?,?,?,?,?)",
        ("Database Design", "Thomas Connolly", 2022, "978-0-123456-49-6", 2, 5)
    )

    conn.execute(
        "INSERT INTO issued_books (BookID, MemberID, IssueDate, DueDate, ReturnDate, Status) VALUES (?,?,?,?,?,?)",
        (1, 1, "2026-05-01", "2026-05-15", None, "Issued")
    )

    conn.execute(
        "INSERT INTO fines (IssueID, Amount, FineDate, PaymentStatus) VALUES (?,?,?,?)",
        (1, 150.0, "2026-05-10", "Pending")
    )

    conn.execute(
        "INSERT INTO reservations (BookID, MemberID, ReservationDate) VALUES (?,?,?)",
        (2, 2, "2026-05-11")
    )

    conn.commit()
    conn.close()
    print("Sample data inserted.")


if __name__ == "__main__":
    seed()

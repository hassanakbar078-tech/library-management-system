CREATE TABLE members (
    MemberID INTEGER PRIMARY KEY AUTOINCREMENT,
    Name TEXT NOT NULL,
    Class TEXT,
    Section TEXT,
    Phone TEXT,
    Email TEXT UNIQUE,
    Password TEXT NOT NULL
);

CREATE TABLE suppliers (
    SupplierID INTEGER PRIMARY KEY AUTOINCREMENT,
    SupplierName TEXT NOT NULL,
    ContactPerson TEXT,
    Phone TEXT,
    Address TEXT
);

CREATE TABLE books (
    BookID INTEGER PRIMARY KEY AUTOINCREMENT,
    Title TEXT NOT NULL,
    Author TEXT,
    PublicationYear INTEGER,
    ISBN TEXT UNIQUE,
    SupplierID INTEGER,
    Quantity INTEGER DEFAULT 1,
    FOREIGN KEY (SupplierID) REFERENCES suppliers(SupplierID)
);

CREATE TABLE issued_books (
    IssueID INTEGER PRIMARY KEY AUTOINCREMENT,
    BookID INTEGER,
    MemberID INTEGER,
    IssueDate DATE NOT NULL,
    DueDate DATE NOT NULL,
    ReturnDate DATE,
    Status TEXT CHECK(Status IN ('Issued', 'Returned', 'Overdue')),
    FOREIGN KEY (BookID) REFERENCES books(BookID),
    FOREIGN KEY (MemberID) REFERENCES members(MemberID)
);

CREATE TABLE staff (
    StaffID INTEGER PRIMARY KEY AUTOINCREMENT,
    Username TEXT NOT NULL UNIQUE,
    Password TEXT NOT NULL,
    Role TEXT CHECK(Role IN ('Admin', 'Librarian')) NOT NULL
);

CREATE TABLE fines (
    FineID INTEGER PRIMARY KEY AUTOINCREMENT,
    IssueID INTEGER,
    Amount REAL NOT NULL,
    FineDate DATE,
    PaymentStatus TEXT CHECK(PaymentStatus IN ('Paid','Pending')) DEFAULT 'Pending',
    FOREIGN KEY (IssueID) REFERENCES issued_books(IssueID)
);

CREATE TABLE reservations (
    ReservationID INTEGER PRIMARY KEY AUTOINCREMENT,
    BookID INTEGER,
    MemberID INTEGER,
    ReservationDate DATE,
    FOREIGN KEY (BookID) REFERENCES books(BookID),
    FOREIGN KEY (MemberID) REFERENCES members(MemberID)
);

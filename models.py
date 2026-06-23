"""Data models for the Library Management System.

This module defines the three core entity classes used throughout the
application: ``Book``, ``User`` (a library member) and ``BorrowingRecord``.
Each class exposes a small, focused set of methods so that the higher-level
``Library`` controller can stay short and readable.

The design follows the principle of separating data objects from
control objects (Martin, 2008): entities here only know about themselves,
while the orchestration lives in ``library.py``.
"""

from datetime import date, timedelta


class Book:
    """Represents a single book title held by the library.

    A ``Book`` tracks how many total copies the library owns and how many
    of those are currently available for loan. ISBNs are stored as strings
    so that leading zeros (common in older ISBN-10 codes) are preserved.
    """

    def __init__(self, book_id, title, author, isbn, genre, total_copies=1):
        """Initialise a new Book instance.

        Args:
            book_id (str): Unique identifier, e.g. ``"B001"``.
            title (str): Book title.
            author (str): Primary author name.
            isbn (str): ISBN-10 or ISBN-13.
            genre (str): Free-text genre label.
            total_copies (int): Number of physical copies owned. Must be >= 1.

        Raises:
            ValueError: If ``total_copies`` is not a positive integer.
        """
        if not isinstance(total_copies, int) or total_copies < 1:
            raise ValueError("total_copies must be a positive integer")

        self.book_id = book_id
        self.title = title
        self.author = author
        self.isbn = isbn
        self.genre = genre
        self.total_copies = total_copies
        self.available_copies = total_copies

    def __str__(self):
        """Return a short human-readable summary of the book."""
        return f"[{self.book_id}] '{self.title}' by {self.author} " \
               f"({self.available_copies}/{self.total_copies} available)"

    def borrow_copy(self):
        """Mark one copy as loaned out.

        Returns:
            bool: True if a copy was successfully borrowed, False if all
            copies are currently on loan.
        """
        if self.available_copies > 0:
            self.available_copies -= 1
            return True
        return False

    def return_copy(self):
        """Mark one copy as returned.

        Returns:
            bool: True if the return was accepted. Returns False if every
            copy was already on the shelf (i.e. nothing to return).
        """
        if self.available_copies < self.total_copies:
            self.available_copies += 1
            return True
        return False

    def is_available(self):
        """Return True if at least one copy is currently available."""
        return self.available_copies > 0

    def update_info(self, **kwargs):
        """Update editable attributes of the book.

        Accepts keyword arguments matching the editable field names
        (``title``, ``author``, ``isbn``, ``genre``, ``total_copies``)
        and silently ignores anything else.

        Args:
            **kwargs: Fields to update.
        """
        editable = {"title", "author", "isbn", "genre", "total_copies"}
        for key, value in kwargs.items():
            if key in editable:
                setattr(self, key, value)
        # Keep the available count valid if total was changed.
        if "total_copies" in kwargs:
            self.available_copies = min(self.available_copies,
                                        self.total_copies)

    def to_dict(self):
        """Serialise the book to a plain dict for CSV writing."""
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "isbn": self.isbn,
            "genre": self.genre,
            "total_copies": self.total_copies,
            "available_copies": self.available_copies,
        }


class User:
    """Represents a registered library member.

    The class keeps a lightweight list of book IDs currently borrowed by
    the member so that the controller can quickly answer "what does this
    user have out?" without scanning every borrowing record.
    """

    def __init__(self, user_id, name, email, phone):
        """Initialise a new User instance.

        Args:
            user_id (str): Unique identifier, e.g. ``"U001"``.
            name (str): Full name of the member.
            email (str): Contact email address.
            phone (str): Contact phone number.
        """
        self.user_id = user_id
        self.name = name
        self.email = email
        self.phone = phone
        self.borrowed_books = []  # list of book_id strings

    def __str__(self):
        """Return a short human-readable summary of the user."""
        return f"[{self.user_id}] {self.name} <{self.email}> " \
               f"-- {len(self.borrowed_books)} book(s) on loan"

    def borrow_book(self, book_id):
        """Record that the user has borrowed ``book_id``.

        Args:
            book_id (str): The ID of the book being borrowed.
        """
        if book_id not in self.borrowed_books:
            self.borrowed_books.append(book_id)

    def return_book(self, book_id):
        """Record that the user has returned ``book_id``.

        Args:
            book_id (str): The ID of the book being returned.

        Returns:
            bool: True if the book was on the user's list, False otherwise.
        """
        if book_id in self.borrowed_books:
            self.borrowed_books.remove(book_id)
            return True
        return False

    def get_borrowed_books(self):
        """Return a copy of the list of currently-borrowed book IDs."""
        return list(self.borrowed_books)

    def add_contact_info(self, email=None, phone=None):
        """Update email and/or phone for the member.

        Args:
            email (str|None): New email, or None to leave unchanged.
            phone (str|None): New phone, or None to leave unchanged.
        """
        if email:
            self.email = email
        if phone:
            self.phone = phone

    def to_dict(self):
        """Serialise the user to a plain dict for CSV writing."""
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "borrowed_books": ";".join(self.borrowed_books),
        }


class BorrowingRecord:
    """Represents a single borrow/return transaction.

    Each record links a ``User`` to a ``Book`` and tracks the dates that
    matter for an overdue-fine calculation: the day the book was borrowed,
    the day it is due back, and (once returned) the actual return date.
    """

    # Loans are due two weeks after the borrow date by default.
    DEFAULT_LOAN_DAYS = 14
    # Overdue books are charged 0.50 currency units per extra day.
    FINE_PER_DAY = 0.50

    def __init__(self, record_id, book_id, user_id,
                 borrow_date, due_date, return_date=None, status="open"):
        """Initialise a BorrowingRecord.

        Args:
            record_id (str): Unique identifier, e.g. ``"R001"``.
            book_id (str): ID of the borrowed book.
            user_id (str): ID of the borrowing member.
            borrow_date (date): When the book was borrowed.
            due_date (date): When the book is due back.
            return_date (date|None): When the book was returned, or None.
            status (str): ``"open"`` or ``"returned"``.
        """
        self.record_id = record_id
        self.book_id = book_id
        self.user_id = user_id
        self.borrow_date = borrow_date
        self.due_date = due_date
        self.return_date = return_date
        self.status = status

    def __str__(self):
        """Return a short human-readable summary of the record."""
        return (f"[{self.record_id}] book {self.book_id} -> "
                f"user {self.user_id} | borrowed {self.borrow_date} | "
                f"due {self.due_date} | status: {self.status}")

    def mark_returned(self, return_date=None):
        """Mark this record as returned.

        Args:
            return_date (date|None): Date of return. Defaults to today.
        """
        self.return_date = return_date or date.today()
        self.status = "returned"

    def is_overdue(self, reference_date=None):
        """Return True if the loan is past its due date and still open.

        Args:
            reference_date (date|None): The "today" to compare against.
                Defaults to ``date.today()``.
        """
        if self.status == "returned":
            return False
        reference_date = reference_date or date.today()
        return reference_date > self.due_date

    def calculate_fine(self, reference_date=None):
        """Compute the overdue fine owed on this record.

        Args:
            reference_date (date|None): Today's date for open records.
                For returned records the stored ``return_date`` is used.

        Returns:
            float: Fine in currency units. Returns 0.0 if not overdue.
        """
        if self.status == "returned":
            if self.return_date is None:
                return 0.0
            end_date = self.return_date
        else:
            end_date = reference_date or date.today()

        if end_date <= self.due_date:
            return 0.0
        days_late = (end_date - self.due_date).days
        return round(days_late * self.FINE_PER_DAY, 2)

    def extend_due_date(self, extra_days=7):
        """Push the due date back by ``extra_days``.

        This is the library's "renew" operation.

        Args:
            extra_days (int): Number of days to extend. Must be positive.

        Returns:
            date: The new due date.

        Raises:
            ValueError: If ``extra_days`` is not a positive integer.
        """
        if not isinstance(extra_days, int) or extra_days <= 0:
            raise ValueError("extra_days must be a positive integer")
        self.due_date = self.due_date + timedelta(days=extra_days)
        return self.due_date

    def to_dict(self):
        """Serialise the record to a plain dict for CSV writing."""
        return {
            "record_id": self.record_id,
            "book_id": self.book_id,
            "user_id": self.user_id,
            "borrow_date": self.borrow_date.isoformat(),
            "due_date": self.due_date.isoformat(),
            "return_date": (self.return_date.isoformat()
                            if self.return_date else ""),
            "status": self.status,
        }

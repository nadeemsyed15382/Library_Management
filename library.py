"""Top-level controller for the Library Management System.

The :class:`Library` class wires together the entity models from
``models.py`` and the persistence helpers in ``file_handler.py``. It is
the only object the user interface in ``main.py`` needs to talk to,
which keeps the menu code short and free of business logic.

This layered design (entity -> controller -> interface) is a simplified
form of the Model-View-Controller pattern described by Gamma et al.
(1994).
"""

from datetime import date

from models import Book, User, BorrowingRecord
import file_handler
import utils


class Library:
    """Manage the books, members and borrowing records of one library.

    The library keeps all data in memory while the program is running
    and persists everything to three CSV files when ``save_data`` is
    called. This approach is simple and adequate for a small library;
    for a larger catalog a database would be more appropriate
    (Lutz, 2013).
    """

    BOOKS_FILE = "data/books.csv"
    USERS_FILE = "data/users.csv"
    RECORDS_FILE = "data/records.csv"

    BOOK_FIELDS = ["book_id", "title", "author", "isbn",
                   "genre", "total_copies", "available_copies"]
    USER_FIELDS = ["user_id", "name", "email", "phone", "borrowed_books"]
    RECORD_FIELDS = ["record_id", "book_id", "user_id",
                     "borrow_date", "due_date", "return_date", "status"]

    def __init__(self, name="GISMA Central Library"):
        """Initialise an empty library.

        Args:
            name (str): Display name of the library.
        """
        self.name = name
        self.books = {}      # book_id -> Book
        self.users = {}      # user_id -> User
        self.records = {}    # record_id -> BorrowingRecord

    # ------------------------------------------------------------------ #
    #  Loading / saving                                                  #
    # ------------------------------------------------------------------ #

    def load_data(self):
        """Load all three CSV files into memory.

        Missing files are treated as empty datasets. Real I/O errors are
        caught and re-raised as ``IOError`` so the caller can show a
        friendly message.
        """
        try:
            self._load_books()
            self._load_users()
            self._load_records()
        except IOError as exc:
            raise IOError(f"Failed to load library data: {exc}") from exc

    def _load_books(self):
        """Read ``BOOKS_FILE`` and rebuild the books dictionary."""
        rows = file_handler.read_csv(self.BOOKS_FILE)
        self.books.clear()
        for row in rows:
            try:
                book = Book(
                    book_id=row["book_id"],
                    title=row["title"],
                    author=row["author"],
                    isbn=row["isbn"],
                    genre=row["genre"],
                    total_copies=int(row["total_copies"]),
                )
                book.available_copies = int(row["available_copies"])
                self.books[book.book_id] = book
            except (KeyError, ValueError) as exc:
                print(f"  ! Skipping malformed book row: {row} ({exc})")

    def _load_users(self):
        """Read ``USERS_FILE`` and rebuild the users dictionary."""
        rows = file_handler.read_csv(self.USERS_FILE)
        self.users.clear()
        for row in rows:
            try:
                user = User(
                    user_id=row["user_id"],
                    name=row["name"],
                    email=row["email"],
                    phone=row["phone"],
                )
                borrowed = row.get("borrowed_books", "")
                if borrowed:
                    user.borrowed_books = borrowed.split(";")
                self.users[user.user_id] = user
            except KeyError as exc:
                print(f"  ! Skipping malformed user row: {row} ({exc})")

    def _load_records(self):
        """Read ``RECORDS_FILE`` and rebuild the records dictionary."""
        rows = file_handler.read_csv(self.RECORDS_FILE)
        self.records.clear()
        for row in rows:
            try:
                record = BorrowingRecord(
                    record_id=row["record_id"],
                    book_id=row["book_id"],
                    user_id=row["user_id"],
                    borrow_date=utils.parse_date(row["borrow_date"]),
                    due_date=utils.parse_date(row["due_date"]),
                    return_date=(utils.parse_date(row["return_date"])
                                 if row.get("return_date") else None),
                    status=row.get("status", "open"),
                )
                self.records[record.record_id] = record
            except (KeyError, ValueError) as exc:
                print(f"  ! Skipping malformed record row: {row} ({exc})")

    def save_data(self):
        """Persist all books, users and records to disk.

        Returns:
            bool: True if all three writes succeeded.
        """
        try:
            file_handler.write_csv(
                self.BOOKS_FILE,
                [b.to_dict() for b in self.books.values()],
                self.BOOK_FIELDS,
            )
            file_handler.write_csv(
                self.USERS_FILE,
                [u.to_dict() for u in self.users.values()],
                self.USER_FIELDS,
            )
            file_handler.write_csv(
                self.RECORDS_FILE,
                [r.to_dict() for r in self.records.values()],
                self.RECORD_FIELDS,
            )
            return True
        except IOError as exc:
            print(f"  ! Could not save data: {exc}")
            return False

    # ------------------------------------------------------------------ #
    #  Book management                                                   #
    # ------------------------------------------------------------------ #

    def add_book(self, title, author, isbn, genre, total_copies=1):
        """Register a brand-new book in the catalogue.

        Args:
            title (str): Book title.
            author (str): Author name.
            isbn (str): ISBN code.
            genre (str): Genre label.
            total_copies (int): Number of physical copies to add.

        Returns:
            Book: The newly created Book object.
        """
        book_id = utils.generate_id("B", list(self.books.keys()))
        book = Book(book_id, title, author, isbn, genre, total_copies)
        self.books[book_id] = book
        return book

    def remove_book(self, book_id):
        """Remove a book from the catalogue.

        Returns:
            bool: True if the book was removed, False if not found or
            if any copies are currently out on loan.
        """
        book = self.books.get(book_id)
        if book is None:
            return False
        if book.available_copies < book.total_copies:
            # Some copies are out -- refuse to delete to avoid dangling
            # borrowing records.
            return False
        del self.books[book_id]
        return True

    def search_books(self, keyword):
        """Return all books whose title or author contains ``keyword``.

        The search is case-insensitive and matches substrings.

        Args:
            keyword (str): Text to search for.

        Returns:
            list[Book]: Matching books, in catalogue order.
        """
        keyword = keyword.lower()
        return [b for b in self.books.values()
                if keyword in b.title.lower()
                or keyword in b.author.lower()
                or keyword in b.genre.lower()]

    def display_all_books(self):
        """Return a list of dicts summarising every book in the catalogue."""
        return [b.to_dict() for b in self.books.values()]

    # ------------------------------------------------------------------ #
    #  User management                                                   #
    # ------------------------------------------------------------------ #

    def register_user(self, name, email, phone):
        """Register a new library member.

        Args:
            name (str): Member's full name.
            email (str): Email address (validated before calling).
            phone (str): Phone number.

        Returns:
            User: The newly created User object.
        """
        user_id = utils.generate_id("U", list(self.users.keys()))
        user = User(user_id, name, email, phone)
        self.users[user_id] = user
        return user

    def remove_user(self, user_id):
        """Remove a member from the registry.

        Returns:
            bool: True if the user was removed, False if not found or
            if the user still has books out on loan.
        """
        user = self.users.get(user_id)
        if user is None:
            return False
        if user.borrowed_books:
            return False
        del self.users[user_id]
        return True

    def display_all_users(self):
        """Return a list of dicts summarising every registered member."""
        return [u.to_dict() for u in self.users.values()]

    # ------------------------------------------------------------------ #
    #  Borrowing                                                         #
    # ------------------------------------------------------------------ #

    def issue_book(self, book_id, user_id, loan_days=None):
        """Lend one copy of ``book_id`` to ``user_id``.

        Args:
            book_id (str): Book to borrow.
            user_id (str): Member borrowing the book.
            loan_days (int|None): Override the default loan length.

        Returns:
            BorrowingRecord: The new record on success.

        Raises:
            ValueError: If the book or user does not exist, or if no
            copy is currently available.
        """
        book = self.books.get(book_id)
        if book is None:
            raise ValueError(f"Book '{book_id}' does not exist")
        user = self.users.get(user_id)
        if user is None:
            raise ValueError(f"User '{user_id}' does not exist")
        if not book.borrow_copy():
            raise ValueError(f"No copies of '{book.title}' are available")

        borrow_date = utils.today_date()
        loan_days = loan_days or BorrowingRecord.DEFAULT_LOAN_DAYS
        due_date = utils.add_days(borrow_date, loan_days)
        record_id = utils.generate_id("R", list(self.records.keys()))

        record = BorrowingRecord(
            record_id=record_id,
            book_id=book_id,
            user_id=user_id,
            borrow_date=borrow_date,
            due_date=due_date,
        )
        self.records[record_id] = record
        user.borrow_book(book_id)
        return record

    def return_book(self, book_id, user_id):
        """Process the return of a book.

        Args:
            book_id (str): Book being returned.
            user_id (str): Member returning it.

        Returns:
            BorrowingRecord: The updated record on success.

        Raises:
            ValueError: If the book, user or open borrowing record
            cannot be found.
        """
        book = self.books.get(book_id)
        if book is None:
            raise ValueError(f"Book '{book_id}' does not exist")
        user = self.users.get(user_id)
        if user is None:
            raise ValueError(f"User '{user_id}' does not exist")

        # Find the most recent open record for this book/user pair.
        open_records = [r for r in self.records.values()
                        if r.book_id == book_id
                        and r.user_id == user_id
                        and r.status == "open"]
        if not open_records:
            raise ValueError(
                f"No open loan found for book {book_id} and user {user_id}"
            )

        record = open_records[-1]
        record.mark_returned(utils.today_date())
        book.return_copy()
        user.return_book(book_id)
        return record

    def renew_book(self, record_id, extra_days=7):
        """Extend the due date on an open loan.

        Args:
            record_id (str): The record to renew.
            extra_days (int): How many extra days to grant.

        Returns:
            BorrowingRecord: The updated record.

        Raises:
            ValueError: If the record does not exist or is not open.
        """
        record = self.records.get(record_id)
        if record is None:
            raise ValueError(f"Record '{record_id}' does not exist")
        if record.status != "open":
            raise ValueError("Only open loans can be renewed")
        record.extend_due_date(extra_days)
        return record

    # ------------------------------------------------------------------ #
    #  Reporting                                                         #
    # ------------------------------------------------------------------ #

    def list_overdue_records(self, reference_date=None):
        """Return all open records that are past their due date."""
        reference_date = reference_date or utils.today_date()
        return [r for r in self.records.values()
                if r.is_overdue(reference_date)]

    def generate_report(self):
        """Return a textual summary of the library's current state.

        The report covers catalogue size, membership, active loans,
        overdue loans and total outstanding fines. It is deliberately
        plain text so it can be printed to the console or written to
        a file without modification.
        """
        total_books = sum(b.total_copies for b in self.books.values())
        available = sum(b.available_copies for b in self.books.values())
        active_loans = [r for r in self.records.values() if r.status == "open"]
        overdue = self.list_overdue_records()
        total_fines = sum(r.calculate_fine() for r in overdue)

        lines = [
            f"=== Report for {self.name} ===",
            f"Catalogue entries : {len(self.books)}",
            f"Total copies      : {total_books}",
            f"Available copies  : {available}",
            f"Registered members: {len(self.users)}",
            f"Active loans      : {len(active_loans)}",
            f"Overdue loans     : {len(overdue)}",
            f"Outstanding fines : {total_fines:.2f}",
        ]
        return "\n".join(lines)

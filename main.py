"""Command-line menu interface for the Library Management System.

This is the entry point of the program. It instantiates a
:class:`library.Library`, loads the saved data from disk, then loops on
a numbered menu until the user chooses to quit.

Only presentation logic lives here -- every business decision is
delegated to the ``Library`` class so that this file can be read
top-to-bottom as a transcript of what the user can do.
"""

import sys

import library
import utils
from models import BorrowingRecord


def print_header(title):
    """Print a section header surrounded by separator lines."""
    print()
    print("=" * 60)
    print(f"  {title}")
    print("=" * 60)


def show_main_menu():
    """Print the top-level menu options."""
    print()
    print("-" * 60)
    print("  LIBRARY MANAGEMENT SYSTEM -- MAIN MENU")
    print("-" * 60)
    print("  1.  Browse catalogue")
    print("  2.  Search books")
    print("  3.  Add a new book")
    print("  4.  Register a new member")
    print("  5.  List members")
    print("  6.  Issue a book (borrow)")
    print("  7.  Return a book")
    print("  8.  Renew a loan")
    print("  9.  View overdue loans")
    print(" 10.  Library report")
    print("  0.  Save & exit")
    print("-" * 60)


def handle_browse(lib):
    """Display every book in the catalogue."""
    print_header("CATALOGUE")
    rows = lib.display_all_books()
    headers = ["book_id", "title", "author", "genre",
               "available_copies", "total_copies"]
    utils.print_table(rows, headers)


def handle_search(lib):
    """Search books by keyword across title, author and genre."""
    print_header("SEARCH BOOKS")
    keyword = utils.prompt_string("Enter keyword: ")
    matches = lib.search_books(keyword)
    if not matches:
        print("  No books matched your search.")
        return
    rows = [b.to_dict() for b in matches]
    headers = ["book_id", "title", "author", "genre",
               "available_copies", "total_copies"]
    utils.print_table(rows, headers)


def handle_add_book(lib):
    """Add a new book to the catalogue."""
    print_header("ADD A NEW BOOK")
    title = utils.prompt_string("Title: ")
    author = utils.prompt_string("Author: ")
    isbn = utils.prompt_string("ISBN: ")
    genre = utils.prompt_string("Genre: ")
    copies = utils.prompt_int("Number of copies: ", minimum=1)
    try:
        book = lib.add_book(title, author, isbn, genre, copies)
        print(f"  + Added: {book}")
    except ValueError as exc:
        print(f"  ! {exc}")


def handle_register_user(lib):
    """Register a new library member."""
    print_header("REGISTER A NEW MEMBER")
    name = utils.prompt_string("Full name: ")
    email = utils.prompt_string("Email: ")
    if not utils.validate_email(email):
        print("  ! That email does not look right. Member not registered.")
        return
    phone = utils.prompt_string("Phone: ")
    user = lib.register_user(name, email, phone)
    print(f"  + Registered: {user}")


def handle_list_users(lib):
    """List all registered library members."""
    print_header("REGISTERED MEMBERS")
    rows = lib.display_all_users()
    headers = ["user_id", "name", "email", "phone", "borrowed_books"]
    utils.print_table(rows, headers)


def handle_issue_book(lib):
    """Lend a book to a member."""
    print_header("ISSUE A BOOK")
    book_id = utils.prompt_string("Book ID: ").upper()
    user_id = utils.prompt_string("Member ID: ").upper()
    try:
        record = lib.issue_book(book_id, user_id)
        print(f"  + Loan created: {record}")
    except ValueError as exc:
        print(f"  ! {exc}")


def handle_return_book(lib):
    """Process a book return."""
    print_header("RETURN A BOOK")
    book_id = utils.prompt_string("Book ID: ").upper()
    user_id = utils.prompt_string("Member ID: ").upper()
    try:
        record = lib.return_book(book_id, user_id)
        fine = record.calculate_fine()
        print(f"  + Returned: {record}")
        if fine > 0:
            print(f"  ! Overdue fine due: {fine:.2f}")
    except ValueError as exc:
        print(f"  ! {exc}")


def handle_renew_book(lib):
    """Renew (extend) an existing loan."""
    print_header("RENEW A LOAN")
    record_id = utils.prompt_string("Record ID: ").upper()
    days = utils.prompt_int("Extra days (default 7): ",
                            minimum=1, maximum=90) or 7
    try:
        record = lib.renew_book(record_id, days)
        new_due = utils.format_date(record.due_date)
        print(f"  + Renewed: new due date {new_due}")
    except ValueError as exc:
        print(f"  ! {exc}")


def handle_overdue(lib):
    """Show all overdue loans."""
    print_header("OVERDUE LOANS")
    overdue = lib.list_overdue_records()
    if not overdue:
        print("  No overdue loans. Well done!")
        return
    rows = []
    for record in overdue:
        fine = record.calculate_fine()
        rows.append({
            "record_id": record.record_id,
            "book_id": record.book_id,
            "user_id": record.user_id,
            "due_date": utils.format_date(record.due_date),
            "fine": f"{fine:.2f}",
        })
    headers = ["record_id", "book_id", "user_id", "due_date", "fine"]
    utils.print_table(rows, headers)


def handle_report(lib):
    """Print the library report."""
    print_header("LIBRARY REPORT")
    print(lib.generate_report())


def main():
    """Program entry point: load data, then loop on the menu."""
    lib = library.Library()
    print(f"\nWelcome to {lib.name}")

    try:
        lib.load_data()
        print(f"Loaded {len(lib.books)} book(s), "
              f"{len(lib.users)} member(s), "
              f"{len(lib.records)} record(s).")
    except IOError as exc:
        print(f"  ! {exc}")
        print("  Starting with an empty catalogue.")

    actions = {
        "1": handle_browse,
        "2": handle_search,
        "3": handle_add_book,
        "4": handle_register_user,
        "5": handle_list_users,
        "6": handle_issue_book,
        "7": handle_return_book,
        "8": handle_renew_book,
        "9": handle_overdue,
        "10": handle_report,
    }

    while True:
        show_main_menu()
        choice = input("Choose an option: ").strip()
        if choice == "0":
            if lib.save_data():
                print("  Data saved. Goodbye!")
            else:
                print("  Could not save data. Exiting anyway.")
            break
        action = actions.get(choice)
        if action is None:
            print("  ! Unknown option. Please try again.")
            continue
        try:
            action(lib)
        except KeyboardInterrupt:
            print("\n  Interrupted. Use option 0 to save and exit.")
        except Exception as exc:  # noqa: BLE001
            # Last-resort safety net so one bad action never crashes
            # the whole program.
            print(f"  ! Unexpected error: {exc}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted by user. Exiting.")
        sys.exit(0)

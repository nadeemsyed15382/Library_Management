"""Utility helpers for the Library Management System.

This module collects small, reusable functions that do not belong to any
single class: input validation, date parsing, ID generation and a couple
of formatting helpers used by the menu interface.

Keeping these helpers out of the class files follows the "functions that
do not need state should not be methods" guideline from PEP 8 (Python
Software Foundation, 2019).
"""

from datetime import date, datetime, timedelta


DATE_FORMAT = "%Y-%m-%d"


def parse_date(date_string):
    """Parse a date string in ISO ``YYYY-MM-DD`` format.

    Args:
        date_string (str): The string to parse.

    Returns:
        date: The corresponding ``date`` object.

    Raises:
        ValueError: If the string is empty or not in the expected format.
    """
    if not date_string or not date_string.strip():
        raise ValueError("Date string is empty")
    return datetime.strptime(date_string.strip(), DATE_FORMAT).date()


def format_date(date_obj):
    """Format a ``date`` object as an ISO ``YYYY-MM-DD`` string.

    Args:
        date_obj (date|None): The date to format.

    Returns:
        str: The formatted date, or ``""`` if ``date_obj`` is None.
    """
    if date_obj is None:
        return ""
    return date_obj.strftime(DATE_FORMAT)


def today_date():
    """Return today's date as a ``date`` object.

    Wrapping ``date.today()`` here makes the rest of the code easier to
    unit-test, because tests can monkey-patch this single function
    instead of patching the entire ``datetime`` module.
    """
    return date.today()


def generate_id(prefix, existing_ids):
    """Generate a new unique ID of the form ``prefix + zero-padded N``.

    The function scans the existing IDs to find the highest numeric
    suffix already used, then increments it by one. For example, if
    ``existing_ids`` contains ``["B001", "B002", "B005"]`` and the
    prefix is ``"B"`` the function returns ``"B006"``.

    Args:
        prefix (str): Single-letter or multi-letter prefix.
        existing_ids (list[str]): IDs already in use.

    Returns:
        str: A new unique ID.
    """
    max_num = 0
    for existing in existing_ids:
        if existing.startswith(prefix):
            try:
                num = int(existing[len(prefix):])
                if num > max_num:
                    max_num = num
            except ValueError:
                # Ignore IDs that don't follow the expected pattern.
                continue
    return f"{prefix}{max_num + 1:03d}"


def validate_email(email):
    """Return True if ``email`` looks like a plausible email address.

    The check is intentionally lightweight: a single ``@`` with at
    least one character on each side and a dot in the domain. This is
    sufficient for a learning project; a production system would use a
    proper regex or a confirmation email.
    """
    if not isinstance(email, str):
        return False
    parts = email.split("@")
    if len(parts) != 2:
        return False
    local, domain = parts
    if not local or "." not in domain:
        return False
    return True


def prompt_int(prompt_text, minimum=None, maximum=None):
    """Prompt the user for an integer, retrying on invalid input.

    Args:
        prompt_text (str): Message shown to the user.
        minimum (int|None): Lowest acceptable value, or None.
        maximum (int|None): Highest acceptable value, or None.

    Returns:
        int: The validated integer entered by the user.
    """
    while True:
        raw = input(prompt_text).strip()
        try:
            value = int(raw)
        except ValueError:
            print("  -> Please enter a whole number.")
            continue
        if minimum is not None and value < minimum:
            print(f"  -> Value must be at least {minimum}.")
            continue
        if maximum is not None and value > maximum:
            print(f"  -> Value must be at most {maximum}.")
            continue
        return value


def prompt_string(prompt_text, allow_empty=False):
    """Prompt the user for a non-empty string, retrying on empty input.

    Args:
        prompt_text (str): Message shown to the user.
        allow_empty (bool): If True, an empty string is accepted.

    Returns:
        str: The validated string entered by the user.
    """
    while True:
        raw = input(prompt_text).strip()
        if raw or allow_empty:
            return raw
        print("  -> This field cannot be empty.")


def prompt_date(prompt_text, default=None):
    """Prompt the user for a date in YYYY-MM-DD format.

    Args:
        prompt_text (str): Message shown to the user.
        default (date|None): If provided, today's date is shown in
            brackets as the suggested value.

    Returns:
        date: The validated date entered by the user (or the default).
    """
    hint = ""
    if default is not None:
        hint = f" [{format_date(default)}]"
    while True:
        raw = input(f"{prompt_text}{hint}: ").strip()
        if not raw and default is not None:
            return default
        try:
            return parse_date(raw)
        except ValueError:
            print("  -> Please use the format YYYY-MM-DD.")


def print_table(rows, headers):
    """Print a list of dicts as a simple aligned text table.

    Args:
        rows (list[dict]): Data rows. Each dict's keys must match the
            entries in ``headers``.
        headers (list[str]): Column names, in display order.
    """
    if not rows:
        print("  (no records to display)")
        return

    # Compute the required column width for each header.
    widths = {h: len(h) for h in headers}
    for row in rows:
        for h in headers:
            widths[h] = max(widths[h], len(str(row.get(h, ""))))

    # Header line.
    line = " | ".join(h.ljust(widths[h]) for h in headers)
    print(line)
    print("-" * len(line))

    # Data rows.
    for row in rows:
        cells = (str(row.get(h, "")).ljust(widths[h]) for h in headers)
        print(" | ".join(cells))


def add_days(a_date, days):
    """Return ``a_date`` shifted by ``days`` days.

    Thin wrapper around ``timedelta`` so callers do not need to import
    the ``datetime`` module themselves.

    Args:
        a_date (date): The starting date.
        days (int): Number of days to add (may be negative).

    Returns:
        date: The new date.
    """
    return a_date + timedelta(days=days)

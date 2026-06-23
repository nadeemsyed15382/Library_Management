"""CSV file I/O helpers for the Library Management System.

This module centralises all disk access so that the rest of the program
never opens a file directly. Concentrating I/O in one place has two
advantages (Lutz, 2013):

1. Exception handling is consistent -- callers receive a clean list of
   dicts or a clean bool, never a half-open file handle.
2. Switching the storage format later (e.g. to JSON or SQLite) would
   only require rewriting this single module.
"""

import csv
import os


def read_csv(filepath):
    """Read a CSV file and return its contents as a list of dicts.

    The first row of the file is treated as the header.

    Args:
        filepath (str): Path to the CSV file to read.

    Returns:
        list[dict]: One dict per data row, keyed by header name. Returns
        an empty list if the file does not exist (this is treated as a
        "fresh install" rather than an error).

    Raises:
        IOError: If the file exists but cannot be opened for reading.
        csv.Error: If the file is malformed CSV that cannot be parsed.
    """
    if not os.path.exists(filepath):
        # Treat missing files as empty datasets -- this makes the first
        # run of the program nicer for a brand-new library.
        return []

    try:
        with open(filepath, mode="r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            return list(reader)
    except (IOError, csv.Error) as exc:
        # Re-raise with a clearer message so the caller can surface it
        # to the end user without leaking the raw traceback.
        raise IOError(f"Could not read CSV file '{filepath}': {exc}") from exc


def write_csv(filepath, rows, fieldnames):
    """Write a list of dicts to a CSV file.

    The directory containing ``filepath`` is created automatically if it
    does not already exist.

    Args:
        filepath (str): Path to the CSV file to write.
        rows (list[dict]): Data rows to write.
        fieldnames (list[str]): Column names; written as the header row.

    Returns:
        bool: True if the write succeeded.

    Raises:
        IOError: If the file cannot be opened for writing.
        csv.Error: If the data cannot be serialised to CSV.
    """
    directory = os.path.dirname(filepath)
    if directory and not os.path.exists(directory):
        os.makedirs(directory)

    try:
        with open(filepath, mode="w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            for row in rows:
                writer.writerow(row)
        return True
    except (IOError, csv.Error) as exc:
        raise IOError(f"Could not write CSV file '{filepath}': {exc}") from exc


def append_csv(filepath, row, fieldnames):
    """Append a single row to a CSV file, creating it if necessary.

    This is a convenience helper for logging-style files (e.g. audit
    trails) where re-writing the whole file on every change would be
    wasteful.

    Args:
        filepath (str): Path to the CSV file to append to.
        row (dict): Single data row to append.
        fieldnames (list[str]): Column names. Used to write a header if
            the file does not yet exist.

    Returns:
        bool: True if the append succeeded.
    """
    directory = os.path.dirname(filepath)
    if directory and not os.path.exists(directory):
        os.makedirs(directory)

    file_exists = os.path.exists(filepath) and os.path.getsize(filepath) > 0
    try:
        with open(filepath, mode="a", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            if not file_exists:
                writer.writeheader()
            writer.writerow(row)
        return True
    except (IOError, csv.Error) as exc:
        raise IOError(f"Could not append to CSV file '{filepath}': {exc}") \
            from exc

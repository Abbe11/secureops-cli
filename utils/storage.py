"""Persistence layer — load and save application data as JSON.

Handles file errors gracefully so the CLI never crashes on a missing or
corrupt data file. Data is stored as a list of user dictionaries.
"""

import json
import os

# data.json lives in the data/ directory next to this package
DATA_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "data.json",
)


def load_data():
    """Load the list of users from disk.

    Returns an empty list if the file is missing or corrupt, so the
    application can start cleanly on first run.
    """
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        # Corrupt file — start fresh rather than crash
        return []


def save_data(data):
    """Save the list of user dictionaries to disk with indentation.

    Creates the data directory if it does not yet exist.
    """
    try:
        os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
        return True
    except OSError as e:
        print(f"Error saving data: {e}")
        return False

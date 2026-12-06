

"""BookVault server: accounts, books, and reading notes."""

import json
import os
import socket

HOST = "127.0.0.1"
PORT = 50000
ACCOUNT_FILE = "accounts.txt"


def ensure_account_file():
    """Create the account file if it does not exist."""
    if not os.path.exists(ACCOUNT_FILE):
        with open(ACCOUNT_FILE, "w", encoding="utf-8"):
            pass


def valid_username(username):
    """Check that usernames contain only ASCII letters and numbers."""
    return (
        isinstance(username, str)
        and bool(username)
        and username.isascii()
        and username.isalnum()
    )


def create_account(username, encrypted_password):
    """Create a new account and save its transformed password."""
    if not isinstance(username, str):
        return False, "Invalid username."

    username = username.strip().lower()

    if not valid_username(username):
        return False, "Username must contain only letters and numbers."

    if not isinstance(encrypted_password, str) or not encrypted_password:
        return False, "Password cannot be empty."

    ensure_account_file()

    with open(ACCOUNT_FILE, "r", encoding="utf-8") as file:
        lines = [line.rstrip("\n") for line in file]

    for index in range(0, len(lines) - 1, 2):
        if lines[index] == username:
            return False, "Username already exists."

    with open(ACCOUNT_FILE, "a", encoding="utf-8") as file:
        file.write(username + "\n")
        file.write(encrypted_password + "\n")

    return True, "Account created successfully."


def check_login(username, encrypted_password):
    """Verify login credentials against the account file."""
    if not isinstance(username, str) or not isinstance(encrypted_password, str):
        return False, ""

    username = username.strip().lower()
    ensure_account_file()

    with open(ACCOUNT_FILE, "r", encoding="utf-8") as file:
        lines = [line.rstrip("\n") for line in file]

    for index in range(0, len(lines) - 1, 2):
        if lines[index] == username and lines[index + 1] == encrypted_password:
            return True, username

    return False, ""


def book_filename(username):
    """Return the book file belonging to a user."""
    return f"books_{username}.txt"


def note_filename(username):
    """Return the notes file belonging to a user."""
    return f"notes_{username}.txt"


def add_book(username, title, words, minutes):
    """Save a book to the user's personal book file."""
    if not isinstance(title, str) or not title.strip():
        return False, "Book title cannot be empty."

    if "\n" in title or "\r" in title:
        return False, "Book title must fit on one line."

    if isinstance(words, bool) or not isinstance(words, int) or words <= 0:
        return False, "Word count must be a positive whole number."

    if isinstance(minutes, bool) or not isinstance(minutes, int) or minutes <= 0:
        return False, "Minutes must be a positive whole number."

    with open(book_filename(username), "a", encoding="utf-8") as file:
        file.write(title.strip() + "\n")
        file.write(str(words) + "\n")
        file.write(str(minutes) + "\n")

    return True, "Book successfully added."


def view_books(username):
    """Retrieve books and calculate reading speed."""
    filename = book_filename(username)

    if not os.path.exists(filename):
        return True, []

    with open(filename, "r", encoding="utf-8") as file:
        lines = [line.rstrip("\n") for line in file]

    if len(lines) % 3 != 0:
        return False, "Book file contains an incomplete record."

    books = []

    try:
        for index in range(0, len(lines), 3):
            title = lines[index]
            words = int(lines[index + 1])
            minutes = int(lines[index + 2])

            if words <= 0 or minutes <= 0:
                return False, "Invalid reading information in saved book."

            books.append({
                "title": title,
                "words": words,
                "minutes": minutes,
                "wpm": round(words / minutes, 2)
            })

    except ValueError:
        return False, "Invalid data found in book file."

    return True, books


def add_note(username, title, location, note):
    """Save a note associated with one of the user's books."""
    if not all(isinstance(value, str) for value in (title, location, note)):
        return False, "Note information must be text."

    title = title.strip()
    location = location.strip()
    note = note.strip()

    if not title or not location or not note:
        return False, "All note fields are required."

    if any("\n" in value or "\r" in value
           for value in (title, location, note)):
        return False, "Note fields must fit on one line."

    success, books = view_books(username)

    if not success:
        return False, books

    if not any(book["title"].casefold() == title.casefold()
               for book in books):
        return False, "That book is not in your library."

    # Save the book title, page/location, and note on separate lines.
    with open(note_filename(username), "a", encoding="utf-8") as file:
        file.write(title + "\n")
        file.write(location + "\n")
        file.write(note + "\n")

    return True, "Note successfully saved."


def view_notes(username):
    """Retrieve all notes belonging to the logged-in user."""
    filename = note_filename(username)

    if not os.path.exists(filename):
        return True, []

    with open(filename, "r", encoding="utf-8") as file:
        lines = [line.rstrip("\n") for line in file]

    if len(lines) % 3 != 0:
        return False, "Notes file contains an incomplete record."

    notes = []

    for index in range(0, len(lines), 3):
        notes.append({
            "title": lines[index],
            "location": lines[index + 1],
            "note": lines[index + 2]
        })

    return True, notes


def process_request(request, session):
    """Process client requests and enforce authentication."""
    if not isinstance(request, dict):
        return {"success": False, "message": "Invalid request."}

    action = request.get("action")

    # Connection test does not require authentication.
    if action == "ping":
        return {
            "success": True,
            "message": "BookVault server is connected."
        }

    # Account creation.
    if action == "create_account":
        success, message = create_account(
            request.get("username"),
            request.get("encrypted_password")
        )

        return {"success": success, "message": message}

    # Login.
    if action == "login":
        success, username = check_login(
            request.get("username"),
            request.get("encrypted_password")
        )

        if success:
            session["username"] = username
            return {
                "success": True,
                "username": username,
                "message": "Login successful. Access granted."
            }

        return {
            "success": False,
            "message": "Incorrect username or password. Access denied."
        }

    # Logout.
    if action == "logout":
        session["username"] = ""
        return {
            "success": True,
            "message": "You have logged out."
        }

    # All remaining operations require a logged-in user.
    username = session.get("username", "")

    if not username:
        return {
            "success": False,
            "message": "Please log in first."
        }

    # Add a book.
    if action == "add_book":
        success, message = add_book(
            username,
            request.get("title"),
            request.get("words"),
            request.get("minutes")
        )

        return {"success": success, "message": message}

    # View books.
    if action == "view_books":
        success, result = view_books(username)

        if not success:
            return {
                "success": False,
                "message": result,
                "books": []
            }

        return {
            "success": True,
            "message": "Books retrieved successfully.",
            "books": result
        }

    # Add a note.
    if action == "add_note":
        success, message = add_note(
            username,
            request.get("title"),
            request.get("location"),
            request.get("note")
        )

        return {"success": success, "message": message}

    # View notes.
    if action == "view_notes":
        success, result = view_notes(username)

        if not success:
            return {
                "success": False,
                "message": result,
                "notes": []
            }

        return {
            "success": True,
            "message": "Notes retrieved successfully.",
            "notes": result
        }

    return {
        "success": False,
        "message": "Unknown request."
    }


def handle_client(connection, address):
    """Handle communication with one connected client."""
    print("Client connected:", address)

    session = {"username": ""}
    buffer = ""

    try:
        with connection:
            while True:
                data = connection.recv(4096)

                if not data:
                    break

                buffer += data.decode("utf-8")

                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)

                    if not line.strip():
                        continue

                    try:
                        request = json.loads(line)
                        response = process_request(request, session)

                    except json.JSONDecodeError:
                        response = {
                            "success": False,
                            "message": "Invalid JSON request."
                        }

                    except Exception:
                        response = {
                            "success": False,
                            "message": "Server could not process request."
                        }

                    response_line = json.dumps(response) + "\n"
                    connection.sendall(response_line.encode("utf-8"))

    except (ConnectionError, OSError) as error:
        print("Connection problem:", error)

    finally:
        print("Client disconnected:", address)


def main():
    """Start the BookVault server."""
    ensure_account_file()

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((HOST, PORT))
        server_socket.listen()

        print(f"BookVault server listening on {HOST}:{PORT}")
        print("Press Ctrl+C to stop.")

        try:
            while True:
                connection, address = server_socket.accept()
                handle_client(connection, address)

        except KeyboardInterrupt:
            print("\nBookVault server shutting down.")


if __name__ == "__main__":
    main()

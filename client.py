"""BookVault client with account creation and login over a TCP socket."""

import json
import socket

from encryption import encrypt

HOST = "127.0.0.1"
PORT = 50000


def send_request(server_file, request):
    """Send one JSON request and return the server's JSON response."""
    request_line = json.dumps(request) + "\n"
    server_file.write(request_line.encode("utf-8"))
    server_file.flush()

    response_line = server_file.readline()

    if response_line == b"":
        raise ConnectionError("The server closed the connection.")

    return json.loads(response_line.decode("utf-8"))


def create_account_menu(server_file):
    """Collect account details and ask the server to create the account."""
    username = input("Choose a username: ").strip().lower()
    password = input("Choose a password: ")

    # Apply the Milestone 2 algorithm before sending the password.
    encrypted_password = encrypt(password)

    response = send_request(server_file, {
        "action": "create_account",
        "username": username,
        "encrypted_password": encrypted_password
    })

    print(response["message"])


def login_menu(server_file):
    """Send login details and return the username if authentication succeeds."""
    username = input("Username: ").strip().lower()
    password = input("Password: ")

    # Use the same transformation used during account creation.
    encrypted_password = encrypt(password)

    response = send_request(server_file, {
        "action": "login",
        "username": username,
        "encrypted_password": encrypted_password
    })

    print(response["message"])

    if response["success"]:
        return response["username"]

    return ""


def account_menu(server_file):
    """Display the account menu until the user exits or logs in."""
    while True:
        print("\nBookVault Account Access")
        print("1. Create an account")
        print("2. Log in")
        print("3. Exit")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            create_account_menu(server_file)
        elif choice == "2":
            username = login_menu(server_file)
            if username != "":
                return username
        elif choice == "3":
            return ""
        else:
            print("Choose an option from 1 to 3.")


def book_menu(server_file, username):
    """Show the logged-in menu and demonstrate protected server requests."""
    choice = ""

    while choice != "3":
        print("\nBookVault -", username)
        print("1. Test server connection")
        print("2. Try a protected book request")
        print("3. Log out")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            response = send_request(server_file, {"action": "ping"})
            print(response["message"])
        elif choice == "2":
            # This demonstrates the server's authenticated-request gate.
            response = send_request(server_file, {"action": "view_books"})
            print(response["message"])
        elif choice == "3":
            response = send_request(server_file, {"action": "logout"})
            print(response["message"])
        else:
            print("Choose an option from 1 to 3.")


def main():
    """Connect to the server and run the account/application menus."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        try:
            client_socket.connect((HOST, PORT))
            print("Connected to the BookVault server.")

            with client_socket.makefile("rwb") as server_file:
                while True:
                    username = account_menu(server_file)

                    if username == "":
                        print("Goodbye.")
                        break

                    book_menu(server_file, username)

        except ConnectionRefusedError:
            print("Could not connect. Make sure server.py is running first.")
        except (OSError, ConnectionError, json.JSONDecodeError) as error:
            print("Communication error:", error)


if __name__ == "__main__":
    main()

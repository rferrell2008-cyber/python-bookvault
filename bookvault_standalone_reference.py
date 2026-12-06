# ------------------------------------------------------------
# BookVault - Reading Tracker
#
# This program lets a user create an account, log in, save books,
# track reading activity, and save notes about books.
#
# This is the current standalone version. It uses local text files
# and does not yet use client-server socket communication.
# ------------------------------------------------------------


# ------------------------------------------------------------
# ENCRYPTION
# ------------------------------------------------------------
def encrypt(text):
    # This variable stores the encrypted characters as they are made.
    result = ""

    # These two numbers create a changing sequence of shifts.
    # The sequence changes after each character is processed.
    first = 1
    second = 1

    # This counts the character's position in the original text.
    position = 0

    # Process the text one character at a time.
    for character in text:
        # ord() converts a character into its numeric character code.
        number = ord(character)

        # Calculate the shift amount using the current sequence value.
        shift = (3 + first) % 95

        # Only change standard printable ASCII characters (codes 32-126).
        if number >= 32 and number <= 126:
            # Characters in even positions are shifted forward.
            if position % 2 == 0:
                number = (number - 32 + shift) % 95 + 32
            # Characters in odd positions are shifted backward.
            else:
                number = (number - 32 - shift) % 95 + 32

            # Convert the changed number back into a character and save it.
            result = result + chr(number)
        else:
            # Keep characters outside the printable ASCII range unchanged.
            result = result + character

        # Update the two numbers to create the next shift in the sequence.
        next_number = (first + second) % 95
        first = second
        second = next_number

        # Move to the next character position.
        position = position + 1

    # Return the completed encrypted text.
    return result


# ------------------------------------------------------------
# ACCOUNT CREATION
# ------------------------------------------------------------
def create_account():
    # Ask for a username, remove spaces from the ends, and make it lowercase.
    username = input("Choose a username: ").strip().lower()

    # Only allow usernames made from ASCII letters and numbers.
    if not username.isalnum() or not username.isascii():
        print("Use letters and numbers only for your username.")
        return

    # Open the account file and check whether this username is already used.
    with open("accounts.txt", "r") as file:
        saved_username = file.readline()

        # Each account is stored as two lines: username, then encrypted password.
        while saved_username != "":
            saved_password = file.readline()

            # Remove the newline before comparing usernames.
            if saved_username.rstrip("\n") == username:
                print("That username already exists.")
                return

            # Read the next username in the file.
            saved_username = file.readline()

    # Ask the new user to choose a password.
    password = input("Choose a password: ")

    # Do not allow an empty password.
    if password == "":
        print("The password cannot be empty.")
        return

    # Check that every password character is in the allowed printable range.
    for character in password:
        if ord(character) < 32 or ord(character) > 126:
            print("Use standard letters, numbers, spaces, or punctuation.")
            return

    # Encrypt the password before saving it so the password is not stored as
    # ordinary readable text in accounts.txt.
    with open("accounts.txt", "a") as file:
        file.write(username + "\n")
        file.write(encrypt(password) + "\n")

    # Tell the user that the account was created.
    print("Account created. You can now log in.")


# ------------------------------------------------------------
# USER LOGIN
# ------------------------------------------------------------
def login():
    # Ask the user for the username and password.
    username = input("Username: ").strip().lower()
    password = input("Password: ")

    # Open the account file and search for the entered username.
    with open("accounts.txt", "r") as file:
        saved_username = file.readline()

        # Read each username/password pair until the end of the file.
        while saved_username != "":
            saved_password = file.readline()

            # When the username matches, encrypt the entered password and
            # compare it with the encrypted password stored in the file.
            if saved_username.rstrip("\n") == username:
                if saved_password.rstrip("\n") == encrypt(password):
                    print("Login successful.")
                    return username

            # Continue to the next saved account if this one did not match.
            saved_username = file.readline()

    # Do not grant access if no matching username/password pair was found.
    print("Incorrect username or password.")
    return ""


# ------------------------------------------------------------
# INPUT VALIDATION FOR NUMBERS
# ------------------------------------------------------------
def get_number(prompt):
    # Ask the user for a number using the supplied prompt message.
    number = input(prompt)

    # Keep asking until the input contains only ASCII digits.
    # This prevents text or negative numbers from being accepted here.
    while not number.isascii() or not number.isdigit():
        print("Enter a whole number of zero or more.")
        number = input(prompt)

    # Convert the validated text into an integer and return it.
    return int(number)


# ------------------------------------------------------------
# ADD A BOOK
# ------------------------------------------------------------
def add_book(username):
    # Get the book title and remove spaces from the beginning and end.
    title = input("Book title: ").strip()

    # A book must have a title before it can be saved.
    if title == "":
        print("The title cannot be empty.")
        return

    # Ask for the number of words read and the time spent reading.
    # get_number() makes sure both entries are whole numbers of zero or more.
    words = get_number("Number of words read: ")
    minutes = get_number("Minutes spent reading: ")

    # Save the book information in a file belonging to this username.
    # Each book uses three lines: title, words read, and minutes spent reading.
    with open("books_" + username + ".txt", "a") as file:
        file.write(title + "\n")
        file.write(str(words) + "\n")
        file.write(str(minutes) + "\n")

    # Confirm that the book information was saved.
    print("Book saved.")


# ------------------------------------------------------------
# VIEW SAVED BOOKS
# ------------------------------------------------------------
def view_books(username):
    # Open the current user's book file and start reading the first title.
    with open("books_" + username + ".txt", "r") as file:
        title = file.readline()

        # If the first line is empty, there are no saved books.
        if title == "":
            print("You have no books saved.")
            return

        # This counter labels the books when they are displayed.
        number = 1

        # Read each book record until there are no more titles.
        while title != "":
            # The next two lines contain the word count and reading time.
            words = int(file.readline())
            minutes = int(file.readline())

            # Display the saved information for this book.
            print()
            print("Book", number)
            print("Title:", title.rstrip("\n"))
            print("Words read:", words)
            print("Reading time:", minutes, "minutes")

            # Calculate and display reading speed when the time is greater
            # than zero. Division by zero is avoided by the if/else check.
            if minutes > 0:
                print("Words per minute:", round(words / minutes, 1))
            else:
                print("Words per minute: No reading time recorded.")

            # Increase the book number and read the next title.
            number = number + 1
            title = file.readline()


# ------------------------------------------------------------
# ADD A NOTE TO A BOOK
# ------------------------------------------------------------
def add_note(username):
    # This list temporarily holds the titles of the user's saved books.
    titles = []

    # Read the book file to collect its titles.
    with open("books_" + username + ".txt", "r") as file:
        title = file.readline()

        # Each book record has three lines, so skip the word count and minutes
        # after saving the title, then read the next title.
        while title != "":
            titles.append(title.rstrip("\n"))
            file.readline()
            file.readline()
            title = file.readline()

    # A note must be connected to a book, so stop if there are no books.
    if len(titles) == 0:
        print("Add a book first.")
        return

    # Display the available books with numbers so the user can choose one.
    for index in range(len(titles)):
        print(index + 1, "-", titles[index])

    # Ask which book the note belongs to.
    choice = get_number("Choose a book number: ")

    # Check that the selected number matches one of the displayed books.
    if choice < 1 or choice > len(titles):
        print("Invalid book number.")
        return

    # Ask where the note belongs and what the note says.
    location = input("Page or chapter: ").strip()
    note = input("Enter your note: ").strip()

    # Do not save an empty note.
    if note == "":
        print("The note cannot be empty.")
        return

    # Save the selected book title, page/chapter, and note as three lines.
    with open("notes_" + username + ".txt", "a") as file:
        file.write(titles[choice - 1] + "\n")
        file.write(location + "\n")
        file.write(note + "\n")

    # Confirm that the note was saved.
    print("Note saved.")


# ------------------------------------------------------------
# VIEW SAVED NOTES
# ------------------------------------------------------------
def view_notes(username):
    # Open the current user's notes file and read the first book title.
    with open("notes_" + username + ".txt", "r") as file:
        title = file.readline()

        # If the file is empty, the user has not saved any notes yet.
        if title == "":
            print("You have no notes saved.")
            return

        # Read each note record. Each record contains three lines:
        # book title, page/chapter, and note text.
        while title != "":
            location = file.readline()
            note = file.readline()

            # Display the note and the book/location it is connected to.
            print()
            print("Book:", title.rstrip("\n"))
            print("Page or chapter:", location.rstrip("\n"))
            print("Note:", note.rstrip("\n"))

            # Read the next note's book title.
            title = file.readline()


# ------------------------------------------------------------
# MAIN BOOKVAULT MENU (AFTER LOGIN)
# ------------------------------------------------------------
def book_menu(username):
    # Open each personal data file in append mode.
    # If a file does not exist, append mode creates it without deleting data.
    with open("books_" + username + ".txt", "a") as file:
        pass

    with open("notes_" + username + ".txt", "a") as file:
        pass

    # Keep displaying the menu until the user selects option 5 (log out).
    choice = ""

    while choice != "5":
        print()
        print("BookVault -", username)
        print("1. Add a book")
        print("2. View books")
        print("3. Add a note")
        print("4. View notes")
        print("5. Log out")

        # Read the user's menu selection.
        choice = input("Choose an option: ").strip()

        # Call the function that matches the selected menu option.
        if choice == "1":
            add_book(username)
        elif choice == "2":
            view_books(username)
        elif choice == "3":
            add_note(username)
        elif choice == "4":
            view_notes(username)
        elif choice == "5":
            print("Logged out.")
        else:
            # Handle choices that are not between 1 and 5.
            print("Choose an option from 1 to 5.")


# ------------------------------------------------------------
# MAIN PROGRAM / ACCOUNT MENU
# ------------------------------------------------------------
def main():
    # Make sure the account file exists. Append mode creates it if needed
    # and does not erase accounts that were already saved.
    with open("accounts.txt", "a") as file:
        pass

    # Keep showing the welcome menu until the user chooses option 3.
    choice = ""

    while choice != "3":
        print()
        print("Welcome to BookVault")
        print("1. Create an account")
        print("2. Log in")
        print("3. Exit")

        # Read the user's selection from the welcome menu.
        choice = input("Choose an option: ").strip()

        # Run the account creation function when option 1 is selected.
        if choice == "1":
            create_account()
        # Run login when option 2 is selected.
        elif choice == "2":
            username = login()

            # Only open the book menu if login returned a valid username.
            if username != "":
                book_menu(username)
        # End the program when option 3 is selected.
        elif choice == "3":
            print("Goodbye.")
        else:
            # Handle invalid welcome menu choices.
            print("Choose an option from 1 to 3.")


# Start the program by calling the main function.
main()

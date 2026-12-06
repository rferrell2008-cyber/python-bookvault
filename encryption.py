# BookVault custom character-shifting algorithm
# This is the algorithm supplied in your Milestone 2 code.
# It is included as a separate module, but is not yet integrated
# into the socket server's account-login process.

def encrypt(text):
    result = ""
    first = 1
    second = 1
    position = 0

    for character in text:
        number = ord(character)
        shift = (3 + first) % 95

        if number >= 32 and number <= 126:
            if position % 2 == 0:
                number = (number - 32 + shift) % 95 + 32
            else:
                number = (number - 32 - shift) % 95 + 32

            result = result + chr(number)
        else:
            result = result + character

        next_number = (first + second) % 95
        first = second
        second = next_number
        position = position + 1

    return result

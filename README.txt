BOOKVAULT PROJECT
=================

FILES
-----
client.py
    Connects to the server, collects account details, encrypts the password
    with your Milestone 2 function, and sends JSON requests.

server.py
    Accepts TCP connections, creates accounts, checks login credentials,
    remembers the authenticated username for that connection, and rejects
    protected reading requests when the user is not logged in.

encryption.py
    Your supplied Milestone 2 custom character-shifting algorithm.

bookvault_standalone_reference.py
    Your original BookVault reading tracker, preserved as a reference.

accounts.txt
    Created automatically by server.py when the server starts.

RUN
---
1. Open this folder in VS Code.
2. Terminal 1:
       python server.py
3. Terminal 2:
       python client.py
4. Create an account, then log in.
5. Choose "Try a protected book request". The server should accept the
   authenticated session and report that the reading feature is not
   connected yet.
6. Log out and exit.

WHAT THIS VERSION IMPLEMENTS
----------------------------
- TCP client/server communication
- Account creation request handled by the server
- Login request handled by the server
- Your Milestone 2 encryption function is applied by the client before
  sending the transformed password
- Account values are stored in accounts.txt
- Server-side session state is tracked for each client connection
- Reading-feature requests are blocked when no user is authenticated


SECURITY / DESIGN NOTE
----------------------
The client transforms the password before sending it, and the server stores
and compares that transformed value. This demonstrates your custom algorithm
within the client/server login flow, but it does not make the custom cipher
secure for real-world use.

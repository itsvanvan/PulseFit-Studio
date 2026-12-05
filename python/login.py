import time
import utils

# Idea for the 30-second lockout countdown 
# adapted from Python docs: time.sleep()
MAX_ATTEMPTS = 3
LOCKOUT_SECONDS = 30


def find_user(username, password):
    """Find a user account matching the supplied username and password."""

    for user in utils.load_records(utils.USERS_FILE, utils.USER_FIELDS):
        if (
            user[utils.USR_USERNAME] == username
            and user[utils.USR_PASSWORD] == password
        ):
            return user

    return None


def login():
    """Prompt for username and password and return (username, role) on success."""

    while True:
        print("\n====================================")
        print("        PULSEFIT STUDIO LOGIN")
        print("====================================")

        for attempt in range(MAX_ATTEMPTS):
            username = input("Username: ").strip()
            password = input("Password: ").strip()

            if not utils.valid_username(username):
                remaining = MAX_ATTEMPTS - attempt - 1

                print(
                    "\nInvalid username format."
                )
                print(
                    "Username must be 4-20 characters using only "
                    "letters, numbers, or underscore."
                )

                if remaining > 0:
                    print(f"{remaining} attempt(s) remaining.")

                continue

            if not utils.valid_password(password):
                remaining = MAX_ATTEMPTS - attempt - 1

                print(
                    "\nInvalid password format."
                )
                print(
                    "Password must be at least 6 characters "
                    "and include a letter and a number."
                )

                if remaining > 0:
                    print(f"{remaining} attempt(s) remaining.")

                continue

            user = find_user(username, password)

            if user is None:
                remaining = MAX_ATTEMPTS - attempt - 1

                if remaining > 0:
                    print(
                        f"\nIncorrect username or password. "
                        f"{remaining} attempt(s) remaining."
                    )
                else:
                    print("\nIncorrect username or password.")

                continue

            if user[utils.USR_STATUS] != utils.STATUS_ACTIVE:
                print(
                    "\nThis account is inactive. "
                    "Please contact the administrator."
                )
                continue

            utils.log_activity(
                "Login",
                username,
                username,
                "User logged in"
            )

            print(
                f"\nWelcome, {username} "
                f"({user[utils.USR_ROLE]})."
            )

            return username, user[utils.USR_ROLE]

        print("\n====================================")
        print("     TOO MANY LOGIN ATTEMPTS")
        print("====================================")
        print("Too many unsuccessful login attempts.")
        print("For security, please wait 30 seconds")
        print("before trying to log in again.")
        print("====================================")

        for remaining_seconds in range(LOCKOUT_SECONDS, 0, -1):
            print(
                f"\rPlease wait {remaining_seconds} second(s)...",
                end="",
                flush=True
            )
            time.sleep(1)

        print("\rYou may now try logging in again.     ")

        print("\n====================================")
        print("       PLEASE TRY AGAIN")
        print("====================================")


if __name__ == "__main__":
    login()
import hashlib
import hmac
from pathlib import Path
import requests
import getpass
from mode import hash_password, save_password_hash, _password_file

def reset_password():
    password = getpass.getpass("What is your new password? ")
    confirm_password = getpass.getpass("Confirm your new password: ")
    if password and password == confirm_password:
        hash_password_new = hash_password(password)
        save_password_hash(hash_password_new)
        print("Password reset successfully!")
        return True
    else:
        print("Passwords are empty or do not match!")
        return False

def verify_recovery_email():
    BASE_URL = "https://radmehr-farhadi.ir/wp-json/radmehros/v1"

    username = input("RRS Username: ").strip()
    password = getpass.getpass("RRS Application Password: ")

    try:
        response = requests.post(
            BASE_URL + "/recovery/request",
            auth=(username, password),
            timeout=30
        )

        response.raise_for_status()
        data = response.json()

        challenge_id = data["challenge_id"]

        print("Recovery code sent!")

        for attempt in range(3):
            code = input("Enter verification code: ").strip()

            response = requests.post(
                BASE_URL + "/recovery/verify",
                auth=(username, password),
                json={
                    "challenge_id": challenge_id,
                    "code": code
                },
                timeout=15
            )

            result = response.json()

            if response.ok and result.get("success"):
                print("Identity verified!")
                return True

            print(result.get("message", "Verification failed."))

            if response.status_code in (401, 403, 410, 429):
                break

    except requests.exceptions.RequestException as e:
        print("Connection failed:", e)

    return False
def forgot_password():
    try:
        return _forgot_password()
    except (OSError, ValueError, KeyError, TypeError):
        print("Recovery could not be completed. Check your private recovery configuration.")
        return False
    except (KeyboardInterrupt, EOFError):
        print("\nRecovery cancelled.")
        return False

def _forgot_password():
    directory = _password_file().parent
    if not all((directory / name).is_file() for name in ("recovery.hash", "recovery_email.txt")):
        print("RRS is not configured on this installation. Developer recovery is private.")
        return False
    print(40 * "=","Radmehr Recovery System",40 * "=")
    print("Who was your best friend in first grade?")
    answer = input(">>> ").strip().casefold()
    path = directory / "recovery.hash"
    with open(path, "r") as file:
        hash1 = file.read()
    salt, saved_hash = hash1.strip().split(":")
    salt = bytes.fromhex(salt)
    saved_hash = bytes.fromhex(saved_hash)
    answer_hash = hashlib.pbkdf2_hmac(
        "sha256",
        answer.encode(),
        salt,
        600_000
    )
    if hmac.compare_digest(answer_hash, saved_hash):
        print("Security question passed!")
    else:
        print("Incorrect answer!")
        return False

    print("What Is Admins Gmail?")
    answer_gmail = input(">>> ").strip().casefold()
    path = directory / "recovery_email.txt"
    with open(path, "r") as file:
        gmail1 = file.read().strip().casefold()
    if answer_gmail == gmail1:
        print("Email verification passed!")
    else:
        print("Incorrect answer!")
        return False
    if verify_recovery_email():
        return reset_password()
    return False
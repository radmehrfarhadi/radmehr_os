from pathlib import Path
import hashlib
import hmac
import sys
import secrets
import getpass

developer_mode = False

def save_password_hash(new_hash):
    path = _password_file()
    temp_path = path.with_suffix(".hash.tmp")

    temp_path.write_text(new_hash, encoding="utf-8")
    temp_path.replace(path)

def hash_password(password):
    salt = secrets.token_bytes(16)
    answer_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        600_000
    )
    return f"{salt.hex()}:{answer_hash.hex()}"

def verify_password(password, stored_hash):
    salt, saved_hash = stored_hash.split(":")
    salt = bytes.fromhex(salt)
    saved_hash = bytes.fromhex(saved_hash)
    entered_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        600_000
    )

    return hmac.compare_digest(entered_hash, saved_hash)

def _password_file():
    if getattr(sys, "frozen", False):
        base = Path(sys.executable).resolve().parent
        if sys.platform == "darwin":
            return base / "data" / "password.hash"
        return base / "radmehr_os" / "password.hash"
    return Path(__file__).resolve().parent / "password.hash"

def mode():
    print("change to developer mode")

    try:
        hash_path = _password_file()
        stored_hash = hash_path.read_text(encoding="utf-8").strip()

        password = getpass.getpass("Password: ")
        if ":" in stored_hash:
            tf = verify_password(password, stored_hash)
        else:
            entered_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
            tf = hmac.compare_digest(stored_hash, entered_hash)
            if tf:
                new_hash = hash_password(password)
                save_password_hash(new_hash)
                print("Password security upgraded!")

        if tf:
            print("Developer mode enabled.")
            return True

        print("Access denied!")
        return False

    except FileNotFoundError:
        print("Developer password file was not found.")
        print("Returning to Settings instead of closing the program.")
        return False
    except BaseException as error:
        print(f"Developer mode error: {type(error).__name__}: {error}")
        print("Returning to Settings instead of closing the program.")
        return False

"""Public MSIX entry point; original source and portable builds remain unchanged."""
import os
import sys
from pathlib import Path

# The installed package is read-only. Relative user files belong in LocalAppData.
def main():
    package = Path(sys.executable).resolve().parent
    data = Path(os.environ["LOCALAPPDATA"]) / "RadmehrOS" / "MSIX"
    data.mkdir(parents=True, exist_ok=True)
    os.chdir(data)
    import mode
    import recovery
    import update
    import settings
    import radmehr_os as app

    def private_mode():
        print("Developer mode is available only in the private developer edition.")
        return False

    def store_update():
        print("MSIX updates are managed through the package distribution channel.")

    def welcome():
        version = (package / "radmehr_os" / "version.txt").read_text(encoding="utf-8").strip()
        print(f"hello welcome to the radmehr_os v{version}!")

    settings.mode = private_mode
    settings.forgot_password = private_mode
    settings.run_update = store_update
    app.hello = welcome
    # Do not call app.main(): it changes cwd back to the installation directory.
    try:
        app.hello()
        app.get_name_and_print()
        app.menu()
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye!")

if __name__ == "__main__":
    main()

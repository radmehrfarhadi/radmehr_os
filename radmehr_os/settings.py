from github_backup import backup
from mode import mode
from recovery import forgot_password
from update import run_update
import sys

def _read_choice():
    try:
        return int(input("Enter your choice: "))
    except ValueError:
        print("Please enter a number!")
        return None

def safe_update():
    try:
        run_update()
    except Exception as error:
        print(f"Update failed: {error}")

def Settings():
    developer_mode = False
    try:
        with open("name_radmehr_os.txt", "r") as file:
            name = file.read()
    except FileNotFoundError:
        name = ""

    while True:
        if developer_mode == True:
            print("1. edit gemini api")
            print("2. edit your name")
            print("3. backup github")
            print("4. show last backup time")
            print("5. edit version")
            print("6. Check for Updates")
            print("7. exit")
            choose = _read_choice()

            if choose is None:
                continue
            if choose == 1:
                gemini_api = input("whats your new gemini api? ")
                with open("api_key_radmehr_os.txt","w") as file:
                    file.write(gemini_api)
            elif choose == 2:
                name = input("whats your new name? ")
                with open("name_radmehr_os.txt","w") as file:
                    file.write(name)
            elif choose == 3:
                backup()
            elif choose == 4:
                try:
                    with open("last_backup.txt", "r") as file:
                        time = file.read()
                    print("Last backup:")
                    print(time)
                except FileNotFoundError:
                    print("No backup found yet.")
            elif choose == 5:
                if getattr(sys, "frozen", False):
                    print("Version editing is only available in Python mode!")
                    continue

                new_version = input("whats new version?")
                with open("radmehr_os/version.txt", "w") as file:
                    file.write(new_version)
            elif choose == 6:
                safe_update()
            elif choose == 7:
                return
            else:
                print("Invalid choice!")

        elif developer_mode == False:
            print("1. edit gemini api")
            print("2. edit your name")
            print("3. enter developer mode")
            print("4. forgot password")
            print("5. Check for Updates")
            print("6. exit")
            choose = _read_choice()

            if choose is None:
                continue
            if choose == 1:
                gemini_api = input("whats your new gemini api? ")
                with open("api_key_radmehr_os.txt","w") as file:
                    file.write(gemini_api)
            elif choose == 2:
                name = input("whats your new name? ")
                with open("name_radmehr_os.txt","w") as file:
                    file.write(name)
            elif choose == 3:
                try:
                    developer_mode = mode()
                except Exception as error:
                    print(f"Could not enter developer mode: {error}")
                    developer_mode = False
            elif choose == 4:
                forgot_password()
            elif choose == 5:
                safe_update()
            elif choose == 6:
                return
            else:
                print("Invalid choice!")

from pathlib import Path
import requests
import zipfile
import hashlib
import tempfile
import shutil
import subprocess
import sys
import os

def download_windows_update(asset):
    url = asset["browser_download_url"]

    temp_dir = Path(tempfile.mkdtemp(prefix="rus_download_"))
    new_exe_path = temp_dir / "radmehr_os.exe"

    try:
        with requests.get(url, stream=True, timeout=30) as update:
            update.raise_for_status()

            with new_exe_path.open("wb") as file:
                for chunk in update.iter_content(chunk_size=8192):
                    file.write(chunk)

        return new_exe_path

    except Exception:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise

def launch_windows_installer(new_exe_path, expected_hash):
    exe_path = Path(sys.executable).resolve()
    pid = os.getpid()
    installer_path = exe_path.parent / "windows_updater.exe"

    if not installer_path.is_file():
        raise FileNotFoundError("Windows updater not found!")

    temp_dir = Path(tempfile.mkdtemp(prefix="radmehr_update_"))
    temp_installer = temp_dir / "windows_updater.exe"

    shutil.copy2(installer_path, temp_installer)

    env = os.environ.copy()
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"

    subprocess.Popen(
        [
            str(temp_installer),
            str(exe_path),
            str(Path(new_exe_path).resolve()),
            str(pid),
            expected_hash
        ],
        cwd=str(temp_dir),
        creationflags=subprocess.CREATE_NEW_CONSOLE,
        env=env
    )

    sys.exit(0)
def get_installation_type():
    if not getattr(sys, "frozen", False):
        return "source"

    if sys.platform == "win32":
        return "windows"

    return "unsupported"
def get_package_name():
    installation = get_installation_type()

    if installation == "source":
        return "radmehr_os_update.zip"
    elif installation == "windows":
        return "radmehr_os.exe"
    raise ValueError

def get_current_version():
    if getattr(sys, "frozen", False):
        if sys.platform == "win32":
            embedded_version = Path(__file__).resolve().with_name("version.txt")
            if embedded_version.is_file():
                return embedded_version.read_text(encoding="utf-8").strip()
        base = Path(sys.executable).resolve().parent
        folder = "data" if sys.platform == "darwin" else "radmehr_os"
        return (base / folder / "version.txt").read_text(encoding="utf-8").strip()
    return Path(__file__).resolve().with_name("version.txt").read_text(encoding="utf-8").strip()
def check_for_update():
    current = tuple(map(int, get_current_version().split(".")))
    latest = tuple(map(int, get_latest_version().split(".")))
    if current < latest:
        print("New update available!")
        return True
    elif current == latest:
        print("You are up to date!")
        return False
    else:
        print("You are using a development version!")
        return False
def download_update(asset):
    url = asset["browser_download_url"]

    update = requests.get(url, stream=True, timeout=30)
    update.raise_for_status()
    with open("update.zip", "wb") as file:
        for chunk in update.iter_content(chunk_size=8192):
            file.write(chunk)
    print("Update downloaded successfully!")
def verify_update():
    if not zipfile.is_zipfile("update.zip"):
        print("Invalid ZIP file!")
        return False

    with zipfile.ZipFile("update.zip", "r") as archive:
        damaged_file = archive.testzip()

    if damaged_file is not None:
        print("Damaged ZIP file!")
        return False

    print("Valid ZIP file!")
    return True
def calculate_checksum(file_path="update.zip"):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    return sha256.hexdigest()
def verify_checksum(expected_hash, file_path="update.zip"):
    actual_hash = calculate_checksum(file_path)
    if expected_hash == actual_hash:
        print("Checksum verified!")
        return True
    print("Checksum mismatch!")
    return False
def launch_installer(expected_version, expected_hash):
    temp_dir = Path(tempfile.mkdtemp(prefix="radmehr_update_"))
    source = Path(__file__).resolve().with_name("updater.py")
    shutil.copy2(source, temp_dir / "updater.py")
    shutil.copy2(Path("update.zip").resolve(), temp_dir / "update.zip")
    install_dir = Path(__file__).resolve().parent
    subprocess.Popen(
        [
            sys.executable,
            str(temp_dir / "updater.py"),
            str(install_dir),
            str(os.getpid()),
            expected_version,
            expected_hash
        ],
        cwd=str(temp_dir)
    )

    sys.exit(0)
def get_release_info():
    # Include experimental releases during RUS testing.
    url = "https://api.github.com/repos/radmehrfarhadi/radmehr_os/releases"
    response = requests.get(url, params={"per_page": 100}, timeout=10)
    response.raise_for_status()
    candidates = []
    for release in response.json():
        if release.get("draft"):
            continue
        tag = release.get("tag_name", "").removeprefix("v")
        parts = tag.split(".")
        if not parts or not all(part.isascii() and part.isdigit() for part in parts):
            continue
        if not any(asset.get("name") == get_package_name()
                   for asset in release.get("assets", [])):
            continue
        candidates.append((tuple(map(int, parts)), release))
    if not candidates:
        raise FileNotFoundError("No compatible RUS release found!")
    return max(candidates, key=lambda item: item[0])[1]

def get_latest_version():
    release = get_release_info()
    version = release["tag_name"]
    return version.removeprefix("v")
def get_update_asset(release):
    for asset in release["assets"]:
        if asset["name"] == get_package_name():
            return asset
    raise FileNotFoundError("Update package not found!")
def get_expected_checksum(asset):
    digest = asset.get("digest")

    if not digest or not digest.startswith("sha256:"):
        raise ValueError("SHA-256 digest not found!")

    checksum = digest.removeprefix("sha256:")

    if len(checksum) != 64:
        raise ValueError("Invalid checksum length!")

    if not all(c in "0123456789abcdef" for c in checksum.lower()):
        raise ValueError("Invalid checksum characters!")

    return checksum.lower()
def run_windows_update(asset, expected_hash, latest):
    new_exe_path = download_windows_update(asset)

    if not verify_checksum(expected_hash, new_exe_path):
        shutil.rmtree(new_exe_path.parent)
        return

    print("Update is ready to install!")
    answer = input(f"Install Radmehr OS {latest}? (y/n): ")

    if answer.strip().lower() != "y":
        shutil.rmtree(new_exe_path.parent)
        print("Update cancelled!")
        return

    launch_windows_installer(new_exe_path, expected_hash)
def supports_windows_update():
    if get_installation_type() != "windows":
        return False

    exe_dir = Path(sys.executable).resolve().parent
    bundle_dir = Path(sys._MEIPASS).resolve()

    return (
        bundle_dir.parent == Path(tempfile.gettempdir()).resolve()
        and bundle_dir.name.startswith("_MEI")
        and (exe_dir / "windows_updater.exe").is_file()
    )
def run_update():
    release = get_release_info()

    current = get_current_version()
    latest = release["tag_name"].removeprefix("v")

    current_version = tuple(map(int, current.split(".")))
    latest_version = tuple(map(int, latest.split(".")))

    if current_version >= latest_version:
        print("No update needed!")
        return

    if False and supports_windows_update():
        asset = get_update_asset(release)
        expected_hash = get_expected_checksum(asset)

        run_windows_update(asset, expected_hash, latest)
        return

    if getattr(sys, "frozen", False):
        print(f"Radmehr OS {latest} is available. Download the new Windows build from GitHub Actions or Releases.")
        print("https://github.com/radmehrfarhadi/radmehr_os/releases")
        print("Automatic installation is currently supported only for Python source builds.")
        return

    asset = get_update_asset(release)
    expected_hash = get_expected_checksum(asset)

    download_update(asset)

    if not verify_checksum(expected_hash):
        return

    if not verify_update():
        return

    print("Update is ready to install!")
    channel = " (experimental pre-release)" if release.get("prerelease") else ""
    answer = input(f"Install Radmehr OS {latest}{channel}? (y/n): ")

    if answer.strip().lower() != "y":
        print("Update cancelled!")
        return

    launch_installer(latest, expected_hash)
if __name__ == "__main__":
    pass
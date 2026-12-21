import sys
from pathlib import Path
import shutil
import tempfile
import zipfile
import psutil
import subprocess
import hashlib

allowed_files = [
    "radmehr_os.py",
    "settings.py",
    "mode.py",
    "recovery.py",
    "ai.py",
    "space.py",
    "games.py",
    "tools.py",
    "github_backup.py",
    "update.py",
    "updater.py",
    "requirements.txt",
    "backup_history.py",
    "rus_security.py"
]

def backup_current_version(install_dir):
    backup_dir = Path(tempfile.mkdtemp(prefix="radmehr_backup_")) / "backup"
    shutil.copytree(install_dir, backup_dir)
    readme = install_dir.parent / "README.md"
    if readme.is_file():
        shutil.copy2(readme, backup_dir.parent / "README.md")
    return backup_dir
def extract_update():
    zip_path = Path(__file__).resolve().with_name("update.zip")
    extract_dir = Path(tempfile.mkdtemp(prefix="rus_extract_"))

    allowed_members = {
        f"radmehr_os-main/radmehr_os/{filename}"
        for filename in allowed_files + ["version.txt"]
    }

    allowed_members.add("radmehr_os-main/README.md")

    with zipfile.ZipFile(zip_path, "r") as archive:
        seen = set()
        total_size = 0

        for member in archive.infolist():
            if member.filename not in allowed_members:
                raise ValueError("Unexpected ZIP member!")

            if member.filename in seen:
                raise ValueError("Duplicate file!")

            if (member.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError("Unsafe symbolic link!")

            seen.add(member.filename)
            total_size += member.file_size

            if total_size > 50 * 1024 * 1024:
                raise ValueError("Update package too large!")

        archive.extractall(extract_dir)

    return extract_dir
def install_update(extract_dir, install_dir, created_files):
    source_dir = extract_dir / "radmehr_os-main" / "radmehr_os"
    for filename in allowed_files:
        source = source_dir / filename
        destination = install_dir / filename
        if source.is_file():
            if not destination.exists():
                created_files.append(destination)
            shutil.copy2(source, destination)
    source = extract_dir / "radmehr_os-main" / "README.md"
    destination = install_dir.parent / "README.md"
    if source.is_file():
        if not destination.exists():
            created_files.append(destination)
        shutil.copy2(source, destination)
def rollback(backup_dir, install_dir, created_files):
    for source in backup_dir.iterdir():
        destination = install_dir / source.name
        if source.is_file() and source.name in allowed_files:
            shutil.copy2(source, destination)
    source = backup_dir.parent / "README.md"
    destination = install_dir.parent / "README.md"
    if source.is_file():
        shutil.copy2(source, destination)
    source2 = backup_dir / "version.txt"
    destination2 = install_dir / "version.txt"
    if source2.is_file():
        shutil.copy2(source2, destination2)
    for file in created_files:
        if file.is_symlink():
            continue

        if file.parent.resolve() == install_dir.resolve():
            if file.name not in allowed_files:
                continue
            backup_file = backup_dir / file.name

        elif file == install_dir.parent / "README.md":
            backup_file = backup_dir.parent / "README.md"

        else:
            continue

        if file.is_file() and not backup_file.exists():
            file.unlink()
def update_version(extract_dir, install_dir):
    source = extract_dir / "radmehr_os-main" / "radmehr_os" / "version.txt"
    destination = install_dir / "version.txt"

    if not source.is_file():
        raise FileNotFoundError("New version file not found!")

    if not destination.is_file():
        raise FileNotFoundError("Current version file not found!")

    shutil.copy2(source, destination)
def validate_destination(install_dir):
    if not install_dir.is_dir():
        raise ValueError("Invalid installation directory!")

    for filename in allowed_files + ["version.txt"]:
        destination = install_dir / filename

        if destination.is_symlink():
            raise ValueError(f"Unsafe destination: {filename}")

        if destination.exists() and not destination.is_file():
            raise ValueError(f"Invalid destination: {filename}")
    readme = install_dir.parent / "README.md"

    if readme.is_symlink():
        raise ValueError("Unsafe README destination!")

    if readme.exists() and not readme.is_file():
        raise ValueError("Invalid README destination!")
def main():
    install_dir = Path(sys.argv[1]).resolve()
    parent_pid = int(sys.argv[2])
    expected_version = sys.argv[3]
    expected_hash = sys.argv[4]
    wait_for_exit(parent_pid)
    verify_package_hash(expected_hash)
    validate_destination(install_dir)

    extract_dir = extract_update()
    validate_package(extract_dir, expected_version)

    created_files = []
    backup_dir = backup_current_version(install_dir)

    try:
        install_update(extract_dir, install_dir, created_files)
        update_version(extract_dir, install_dir)

    except Exception:
        rollback(backup_dir, install_dir, created_files)
        raise

    restart_radmehr_os(install_dir)
def test_rollback():
    test_dir = Path(tempfile.mkdtemp(prefix="rus_test_"))
    test_install_dir = test_dir / "radmehr_os"
    test_install_dir.mkdir()

    file = test_install_dir / "settings.py"
    file.write_text("OLD VERSION")

    backup_dir = backup_current_version(test_install_dir)

    file.write_text("NEW VERSION")

    new_file = test_install_dir / "ai.py"
    new_file.write_text("NEW FILE")

    rollback(backup_dir, test_install_dir, [new_file])

    assert file.read_text() == "OLD VERSION"
    assert not new_file.exists()

    print("Rollback test passed!")
def test_installation():
    test_dir = Path(tempfile.mkdtemp(prefix="rus_install_test_"))

    test_install_dir = test_dir / "installed"
    test_install_dir.mkdir()

    extract_dir = test_dir / "extracted"
    source_dir = extract_dir / "radmehr_os-main" / "radmehr_os"
    source_dir.mkdir(parents=True)

    (test_install_dir / "settings.py").write_text("OLD VERSION")
    (test_install_dir / "version.txt").write_text("1.1")

    (source_dir / "settings.py").write_text("NEW VERSION")
    (source_dir / "version.txt").write_text("1.2")

    install_update(extract_dir, test_install_dir, [])
    update_version(extract_dir, test_install_dir)

    assert (test_install_dir / "settings.py").read_text() == "NEW VERSION"
    assert (test_install_dir / "version.txt").read_text() == "1.2"

    print("Installation test passed!")
def test_failed_installation():
    test_dir = Path(tempfile.mkdtemp(prefix="rus_fail_test_"))
    test_install_dir = test_dir / "installed"
    test_install_dir.mkdir()

    file = test_install_dir / "settings.py"
    file.write_text("OLD VERSION")

    backup_dir = backup_current_version(test_install_dir)
    created_files = []

    try:
        file.write_text("NEW VERSION")

        new_file = test_install_dir / "ai.py"
        created_files.append(new_file)
        new_file.write_text("NEW FILE")

        raise RuntimeError("Simulated failure!")

    except RuntimeError:
        rollback(backup_dir, test_install_dir, created_files)

    assert file.read_text() == "OLD VERSION"
    assert not new_file.exists()

    print("Failed installation test passed!")
def wait_for_exit(pid):
    try:
        process = psutil.Process(pid)
        process.wait(timeout=30)
    except psutil.NoSuchProcess:
        pass
def restart_radmehr_os(install_dir):
    options = {}

    if sys.platform == "win32":
        options["creationflags"] = subprocess.CREATE_NEW_CONSOLE

    subprocess.Popen(
        [sys.executable, str(install_dir / "radmehr_os.py")],
        cwd=str(install_dir.parent),
        **options
    )
def validate_package(extract_dir, expected_version):
    source_dir = extract_dir / "radmehr_os-main" / "radmehr_os"

    for filename in allowed_files + ["version.txt"]:
        if not (source_dir / filename).is_file():
            raise FileNotFoundError(f"Missing file: {filename}")

    version = (source_dir / "version.txt").read_text().strip()

    if version != expected_version:
        raise ValueError("Update version mismatch!")
def verify_package_hash(expected_hash):
    zip_path = Path(__file__).resolve().with_name("update.zip")

    sha256 = hashlib.sha256()

    with zip_path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    if sha256.hexdigest() != expected_hash:
        raise ValueError("Update checksum mismatch!")
if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test_rollback()
        test_installation()
        test_failed_installation()

    elif len(sys.argv) == 5:
        main()

    else:
        print("Invalid installer arguments!")
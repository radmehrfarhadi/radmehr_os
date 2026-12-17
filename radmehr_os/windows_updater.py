import psutil
import hashlib
from pathlib import Path
import tempfile
import shutil
import os
import sys
import subprocess

def wait_for_exit(pid):
    try:
        process = psutil.Process(pid)
        process.wait(timeout=30)
    except psutil.NoSuchProcess:
        pass
def verify_package_hash(exe_path, expected_hash):
    exe_path = Path(exe_path)

    sha256 = hashlib.sha256()

    with exe_path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    if sha256.hexdigest() != expected_hash:
        raise ValueError("Update checksum mismatch!")
def backup_current_version(exe_path):
    exe_path = Path(exe_path)

    backup_dir = Path(tempfile.mkdtemp(prefix="radmehr_backup_"))
    backup_path = backup_dir / exe_path.name

    shutil.copy2(exe_path, backup_path)

    return backup_path
def rollback(backup_exe_path, exe_path):
    backup_exe_path = Path(backup_exe_path)
    exe_path = Path(exe_path)

    with tempfile.TemporaryDirectory(dir=exe_path.parent) as temp_dir:
        temp_path = Path(temp_dir) / exe_path.name

        shutil.copy2(backup_exe_path, temp_path)
        os.replace(temp_path, exe_path)
def replace_exe(new_exe_path, exe_path, expected_hash):
    new_exe_path = Path(new_exe_path)
    exe_path = Path(exe_path)
    with tempfile.TemporaryDirectory(dir=exe_path.parent) as temp_dir:
        temp_path = Path(temp_dir) / exe_path.name
        shutil.copy2(new_exe_path, temp_path)
        verify_package_hash(temp_path, expected_hash)
        os.replace(temp_path, exe_path)
def test_backup():
    with tempfile.TemporaryDirectory() as temp_dir:
        exe_path = Path(temp_dir) / "radmehr_os.exe"
        exe_path.write_bytes(b"OLD VERSION")
        backup_path = backup_current_version(exe_path)
        assert backup_path.read_bytes() == b"OLD VERSION"
        shutil.rmtree(backup_path.parent)
    print("Backup test passed!")

def test_replace():
    with tempfile.TemporaryDirectory() as temp_dir:
        exe_path = Path(temp_dir) / "radmehr_os.exe"
        new_exe_path = Path(temp_dir) / "new_radmehr_os.exe"
        exe_path.write_bytes(b"OLD VERSION")
        new_exe_path.write_bytes(b"NEW VERSION")
        expected_hash = hashlib.sha256(b"NEW VERSION").hexdigest()
        replace_exe(new_exe_path, exe_path, expected_hash)
        assert exe_path.read_bytes() == b"NEW VERSION"
    print("Replace test passed!")
def test_rollback():
    with tempfile.TemporaryDirectory() as temp_dir:
        exe_path = Path(temp_dir) / "radmehr_os.exe"
        exe_path.write_bytes(b"OLD VERSION")
        backup_path = backup_current_version(exe_path)
        exe_path.write_bytes(b"NEW VERSION")
        rollback(backup_path, exe_path)
        assert exe_path.read_bytes() == b"OLD VERSION"
        shutil.rmtree(backup_path.parent)
    print("Rollback test passed!")
def test_invalid_checksum():
    with tempfile.TemporaryDirectory() as temp_dir:
        exe_path = Path(temp_dir) / "radmehr_os.exe"
        new_exe_path = Path(temp_dir) / "new_radmehr_os.exe"
        exe_path.write_bytes(b"OLD VERSION")
        new_exe_path.write_bytes(b"NEW VERSION")
        expected_hash = "0" * 64
        try:
            replace_exe(new_exe_path, exe_path, expected_hash)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid checksum was accepted!")
        assert exe_path.read_bytes() == b"OLD VERSION"
    print("invalid checksum test passed!")

def main():
    exe_path = Path(sys.argv[1])
    new_exe_path = Path(sys.argv[2])
    pid = int(sys.argv[3])
    expected_hash = sys.argv[4]
    if not exe_path.is_file():
        raise FileNotFoundError("Current EXE not found!")

    if not new_exe_path.is_file():
        raise FileNotFoundError("New EXE not found!")

    if exe_path.samefile(new_exe_path):
        raise ValueError("Update file cannot be the current EXE!")
    verify_package_hash(new_exe_path, expected_hash)
    wait_for_exit(pid)
    backup_path = backup_current_version(exe_path)
    try:
        replace_exe(new_exe_path, exe_path, expected_hash)
    except Exception:
        rollback(backup_path, exe_path)
        raise
    restart_radmehr_os(exe_path)
def restart_radmehr_os(exe_path):
    exe_path = Path(exe_path).resolve()

    return subprocess.Popen(
        [str(exe_path)],
        cwd=str(exe_path.parent),
        creationflags=subprocess.CREATE_NEW_CONSOLE
    )

if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test_backup()
        test_replace()
        test_rollback()
        test_invalid_checksum()

    elif len(sys.argv) == 5:
        main()

    else:
        print("Invalid installer arguments!")
import psutil
import hashlib
from pathlib import Path
import tempfile
import shutil
import os
import sys
import subprocess
import time
from unittest.mock import patch
from rus_security import verify_manifest, verify_version, verify_file
import json
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature

def cleanup_backup(backup_path):
    backup_path = Path(backup_path)
    if not backup_path.parent.name.startswith("radmehr_backup_"):
        raise ValueError("Invalid backup directory!")
    shutil.rmtree(backup_path.parent)

def test_retry_timeout():
    with tempfile.TemporaryDirectory() as temp_dir:
        exe_path = Path(temp_dir) / "radmehr_os.exe"
        new_exe_path = Path(temp_dir) / "new_radmehr_os.exe"

        exe_path.write_bytes(b"OLD VERSION")
        new_exe_path.write_bytes(b"NEW VERSION")

        expected_hash = hashlib.sha256(b"NEW VERSION").hexdigest()

        error = PermissionError("File is locked!")
        error.winerror = 32
        with (
            patch("os.replace", side_effect=error),
            patch("time.monotonic", side_effect=[0, 31])
        ):
            try:
                replace_exe(new_exe_path, exe_path, expected_hash)
            except PermissionError:
                pass
            else:
                raise AssertionError("Timeout was ignored!")

        assert exe_path.read_bytes() == b"OLD VERSION"

    print("Retry timeout test passed!")

def test_restart_failure():
    with tempfile.TemporaryDirectory() as temp_dir:
        exe_path = Path(temp_dir) / "radmehr_os.exe"
        new_exe_path = Path(temp_dir) / "new_radmehr_os.exe"
        manifest_path = Path(temp_dir) / "manifest.json"
        signature_path = Path(temp_dir) / "manifest.sig"

        exe_path.write_bytes(b"OLD VERSION")
        new_exe_path.write_bytes(b"NEW VERSION")

        expected_hash = hashlib.sha256(b"NEW VERSION").hexdigest()

        manifest = {"schema": 1, "platform": "windows", "filename": "radmehr_os.exe", "version": "2.0.0", "sha256": expected_hash, "size": new_exe_path.stat().st_size}

        manifest = json.dumps(manifest)
        manifest_path.write_text(manifest)

        test_private_key = Ed25519PrivateKey.generate()
        signature = test_private_key.sign(manifest_path.read_bytes())
        signature_path.write_bytes(signature)

        test_public_key = test_private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )

        args = [
            "windows_updater.py",
            str(exe_path),
            str(new_exe_path),
            str(os.getpid()),
            str(manifest_path),
            str(signature_path),
            "1.2.4"
        ]

        with (
            patch("rus_security.PUBLIC_KEY", test_public_key),
            patch.object(sys, "argv", args),
            patch(f"{__name__}.wait_for_exit", return_value=None),
            patch(f"{__name__}.restart_radmehr_os",
                  side_effect=OSError("Restart failed!"))
        ):
            try:
                main()
            except OSError as error:
                assert str(error) == "Restart failed!"
            else:
                raise AssertionError("Restart failure was ignored!")

        assert exe_path.read_bytes() == b"OLD VERSION"

    print("Restart failure test passed!")

def test_retry():
    with tempfile.TemporaryDirectory() as temp_dir:
        exe_path = Path(temp_dir) / "radmehr_os.exe"
        new_exe_path = Path(temp_dir) / "new_radmehr_os.exe"
        exe_path.write_bytes(b"OLD VERSION")
        new_exe_path.write_bytes(b"NEW VERSION")
        expected_hash = hashlib.sha256(b"NEW VERSION").hexdigest()
        real_replace = os.replace
        attempts = 0
        def fake_replace(src, dst):
            nonlocal attempts
            attempts += 1

            if attempts <= 2:
                error = PermissionError("File is locked!")
                error.winerror = 32
                raise error

            return real_replace(src, dst)
        with patch("os.replace", side_effect=fake_replace):
            replace_exe(new_exe_path, exe_path, expected_hash)

        assert attempts == 3
        assert exe_path.read_bytes() == b"NEW VERSION"

    print("Retry test passed!")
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
        deadline = time.monotonic() + 30

        while True:
            try:
                os.replace(temp_path, exe_path)
                break

            except PermissionError as error:
                if getattr(error, "winerror", None) not in (5, 32, 33):
                    raise

                if time.monotonic() >= deadline:
                    raise

                time.sleep(0.5)
def test_backup():
    with tempfile.TemporaryDirectory() as temp_dir:
        exe_path = Path(temp_dir) / "radmehr_os.exe"
        exe_path.write_bytes(b"OLD VERSION")
        backup_path = backup_current_version(exe_path)
        assert backup_path.read_bytes() == b"OLD VERSION"
        cleanup_backup(backup_path)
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
        cleanup_backup(backup_path)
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

def test_invalid_signature():
    with tempfile.TemporaryDirectory() as temp_dir:
        exe_path = Path(temp_dir) / "radmehr_os.exe"
        new_exe_path = Path(temp_dir) / "new_radmehr_os.exe"
        manifest_path = Path(temp_dir) / "manifest.json"
        signature_path = Path(temp_dir) / "manifest.sig"

        exe_path.write_bytes(b"OLD VERSION")
        new_exe_path.write_bytes(b"NEW VERSION")

        expected_hash = hashlib.sha256(b"NEW VERSION").hexdigest()

        manifest = {"schema": 1, "platform": "windows", "filename": "radmehr_os.exe", "version": "2.0.0", "sha256": expected_hash, "size": new_exe_path.stat().st_size}
        
        manifest = json.dumps(manifest)
        signature_path.write_bytes(b"\x00" * 64)
        manifest_path.write_text(manifest)
        args = [
            "windows_updater.py",
            str(exe_path),
            str(new_exe_path),
            str(os.getpid()),
            str(manifest_path),
            str(signature_path),
            "1.2.4"
        ]
        with (
            patch.object(sys, "argv", args),
            patch(f"{__name__}.wait_for_exit") as mock_wait,
            patch(f"{__name__}.backup_current_version") as mock_backup,
            patch(f"{__name__}.replace_exe") as mock_replace,
            patch(f"{__name__}.restart_radmehr_os") as mock_restart
        ):
            try:
                main()
            except InvalidSignature:
                pass
            else:
                raise AssertionError("Invalid signature was accepted!")

            mock_wait.assert_not_called()
            mock_backup.assert_not_called()
            mock_replace.assert_not_called()
            mock_restart.assert_not_called()

        assert exe_path.read_bytes() == b"OLD VERSION"

    print("Invalid signature test passed!")

def test_tampered_manifest():
    with tempfile.TemporaryDirectory() as temp_dir:
        exe_path = Path(temp_dir) / "radmehr_os.exe"
        new_exe_path = Path(temp_dir) / "new_radmehr_os.exe"
        manifest_path = Path(temp_dir) / "manifest.json"
        signature_path = Path(temp_dir) / "manifest.sig"
        exe_path.write_bytes(b"OLD VERSION")
        new_exe_path.write_bytes(b"NEW VERSION")
        expected_hash = hashlib.sha256(b"NEW VERSION").hexdigest()
        manifest = {
            "schema": 1,
            "platform": "windows",
            "filename": "radmehr_os.exe",
            "version": "2.0.0",
            "sha256": expected_hash,
            "size": new_exe_path.stat().st_size
        }

        manifest = json.dumps(manifest)
        manifest_path.write_text(manifest)
        test_private_key = Ed25519PrivateKey.generate()
        signature = test_private_key.sign(manifest_path.read_bytes())
        signature_path.write_bytes(signature)

        test_public_key = test_private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        tampered_manifest = manifest.replace("2.0.0", "9.0.0")
        manifest_path.write_text(tampered_manifest)
        args = [
            "windows_updater.py",
            str(exe_path),
            str(new_exe_path),
            str(os.getpid()),
            str(manifest_path),
            str(signature_path),
            "1.2.4"
        ]
        with (
            patch("rus_security.PUBLIC_KEY", test_public_key),
            patch.object(sys, "argv", args),
            patch(f"{__name__}.wait_for_exit") as mock_wait,
            patch(f"{__name__}.backup_current_version") as mock_backup,
            patch(f"{__name__}.replace_exe") as mock_replace,
            patch(f"{__name__}.restart_radmehr_os") as mock_restart
        ):
            try:
                main()
            except InvalidSignature:
                pass
            else:
                raise AssertionError("Tampered manifest was accepted!")
            mock_wait.assert_not_called()
            mock_backup.assert_not_called()
            mock_replace.assert_not_called()
            mock_restart.assert_not_called()

        assert exe_path.read_bytes() == b"OLD VERSION"

    print("Tampered manifest test passed!")
def test_tampered_exe():
    with tempfile.TemporaryDirectory() as temp_dir:
        exe_path = Path(temp_dir) / "radmehr_os.exe"
        new_exe_path = Path(temp_dir) / "new_radmehr_os.exe"
        manifest_path = Path(temp_dir) / "manifest.json"
        signature_path = Path(temp_dir) / "manifest.sig"
        exe_path.write_bytes(b"OLD VERSION")
        new_exe_path.write_bytes(b"NEW VERSION")

        expected_hash = hashlib.sha256(b"NEW VERSION").hexdigest()
        manifest = {
            "schema": 1,
            "platform": "windows",
            "filename": "radmehr_os.exe",
            "version": "2.0.0",
            "sha256": expected_hash,
            "size": new_exe_path.stat().st_size
        }

        manifest = json.dumps(manifest)
        manifest_path.write_text(manifest)
        test_private_key = Ed25519PrivateKey.generate()
        signature = test_private_key.sign(manifest_path.read_bytes())
        signature_path.write_bytes(signature)

        test_public_key = test_private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        new_exe_path.write_bytes(b"BAD VERSION")
        args = [
            "windows_updater.py",
            str(exe_path),
            str(new_exe_path),
            str(os.getpid()),
            str(manifest_path),
            str(signature_path),
            "1.2.4"
        ]
        with (
            patch("rus_security.PUBLIC_KEY", test_public_key),
            patch.object(sys, "argv", args),
            patch(f"{__name__}.wait_for_exit") as mock_wait,
            patch(f"{__name__}.backup_current_version") as mock_backup,
            patch(f"{__name__}.replace_exe") as mock_replace,
            patch(f"{__name__}.restart_radmehr_os") as mock_restart
        ):
            try:
                main()
            except ValueError as error:
                assert str(error) == "SHA-256 mismatch!"
            else:
                raise AssertionError
            mock_wait.assert_not_called()
            mock_backup.assert_not_called()
            mock_replace.assert_not_called()
            mock_restart.assert_not_called()
        assert exe_path.read_bytes() == b"OLD VERSION"
    print("Tampered EXE test passed!")

def test_downgrade():
    with tempfile.TemporaryDirectory() as temp_dir:
        exe_path = Path(temp_dir) / "radmehr_os.exe"
        new_exe_path = Path(temp_dir) / "new_radmehr_os.exe"
        manifest_path = Path(temp_dir) / "manifest.json"
        signature_path = Path(temp_dir) / "manifest.sig"
        exe_path.write_bytes(b"OLD VERSION")
        new_exe_path.write_bytes(b"NEW VERSION")

        expected_hash = hashlib.sha256(b"NEW VERSION").hexdigest()
        manifest = {
            "schema": 1,
            "platform": "windows",
            "filename": "radmehr_os.exe",
            "version": "1.2.3",
            "sha256": expected_hash,
            "size": new_exe_path.stat().st_size
        }

        manifest = json.dumps(manifest)
        manifest_path.write_text(manifest)
        test_private_key = Ed25519PrivateKey.generate()
        signature = test_private_key.sign(manifest_path.read_bytes())
        signature_path.write_bytes(signature)

        test_public_key = test_private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        args = [
            "windows_updater.py",
            str(exe_path),
            str(new_exe_path),
            str(os.getpid()),
            str(manifest_path),
            str(signature_path),
            "1.2.4"
        ]
        with (
            patch("rus_security.PUBLIC_KEY", test_public_key),
            patch.object(sys, "argv", args),
            patch(f"{__name__}.wait_for_exit") as mock_wait,
            patch(f"{__name__}.backup_current_version") as mock_backup,
            patch(f"{__name__}.replace_exe") as mock_replace,
            patch(f"{__name__}.restart_radmehr_os") as mock_restart
        ):
            try:
                main()
            except ValueError as error:
                assert str(error) == "Downgrade or replay detected!"
            else:
                raise AssertionError
            mock_wait.assert_not_called()
            mock_backup.assert_not_called()
            mock_replace.assert_not_called()
            mock_restart.assert_not_called()
        assert exe_path.read_bytes() == b"OLD VERSION"
    print("Downgrade test passed!")

def test_replay():
    with tempfile.TemporaryDirectory() as temp_dir:
        exe_path = Path(temp_dir) / "radmehr_os.exe"
        new_exe_path = Path(temp_dir) / "new_radmehr_os.exe"
        manifest_path = Path(temp_dir) / "manifest.json"
        signature_path = Path(temp_dir) / "manifest.sig"
        exe_path.write_bytes(b"OLD VERSION")
        new_exe_path.write_bytes(b"NEW VERSION")

        expected_hash = hashlib.sha256(b"NEW VERSION").hexdigest()
        manifest = {
            "schema": 1,
            "platform": "windows",
            "filename": "radmehr_os.exe",
            "version": "1.2.4",
            "sha256": expected_hash,
            "size": new_exe_path.stat().st_size
        }

        manifest = json.dumps(manifest)
        manifest_path.write_text(manifest)
        test_private_key = Ed25519PrivateKey.generate()
        signature = test_private_key.sign(manifest_path.read_bytes())
        signature_path.write_bytes(signature)

        test_public_key = test_private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        args = [
            "windows_updater.py",
            str(exe_path),
            str(new_exe_path),
            str(os.getpid()),
            str(manifest_path),
            str(signature_path),
            "1.2.4"
        ]
        with (
            patch("rus_security.PUBLIC_KEY", test_public_key),
            patch.object(sys, "argv", args),
            patch(f"{__name__}.wait_for_exit") as mock_wait,
            patch(f"{__name__}.backup_current_version") as mock_backup,
            patch(f"{__name__}.replace_exe") as mock_replace,
            patch(f"{__name__}.restart_radmehr_os") as mock_restart
        ):
            try:
                main()
            except ValueError as error:
                assert str(error) == "Downgrade or replay detected!"
            else:
                raise AssertionError
            mock_wait.assert_not_called()
            mock_backup.assert_not_called()
            mock_replace.assert_not_called()
            mock_restart.assert_not_called()
        assert exe_path.read_bytes() == b"OLD VERSION"
    print("Replay test passed!")

def test_successful_update():
    with tempfile.TemporaryDirectory() as temp_dir:
        exe_path = Path(temp_dir) / "radmehr_os.exe"
        new_exe_path = Path(temp_dir) / "new_radmehr_os.exe"
        manifest_path = Path(temp_dir) / "manifest.json"
        signature_path = Path(temp_dir) / "manifest.sig"
        exe_path.write_bytes(b"OLD VERSION")
        new_exe_path.write_bytes(b"NEW VERSION")

        expected_hash = hashlib.sha256(b"NEW VERSION").hexdigest()
        manifest = {
            "schema": 1,
            "platform": "windows",
            "filename": "radmehr_os.exe",
            "version": "2.0.0",
            "sha256": expected_hash,
            "size": new_exe_path.stat().st_size
        }

        manifest = json.dumps(manifest)
        manifest_path.write_text(manifest)
        test_private_key = Ed25519PrivateKey.generate()
        signature = test_private_key.sign(manifest_path.read_bytes())
        signature_path.write_bytes(signature)

        test_public_key = test_private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        args = [
            "windows_updater.py",
            str(exe_path),
            str(new_exe_path),
            str(os.getpid()),
            str(manifest_path),
            str(signature_path),
            "1.2.4"
        ]
        with (
            patch("rus_security.PUBLIC_KEY", test_public_key),
            patch.object(sys, "argv", args),
            patch(f"{__name__}.wait_for_exit") as mock_wait,
            patch.object(tempfile, "tempdir", temp_dir),
            patch(f"{__name__}.restart_radmehr_os") as mock_restart
        ):
            main()
            mock_wait.assert_called_once_with(os.getpid())
            mock_restart.assert_called_once_with(exe_path)
        assert exe_path.read_bytes() == b"NEW VERSION"
        backups = list(Path(temp_dir).glob("radmehr_backup_*/radmehr_os.exe"))
        assert len(backups) == 1
        assert backups[0].read_bytes() == b"OLD VERSION"
    print("Successful update test passed!")

def test_invalid_file_size():
    with tempfile.TemporaryDirectory() as temp_dir:
        exe_path = Path(temp_dir) / "radmehr_os.exe"
        new_exe_path = Path(temp_dir) / "new_radmehr_os.exe"
        manifest_path = Path(temp_dir) / "manifest.json"
        signature_path = Path(temp_dir) / "manifest.sig"
        exe_path.write_bytes(b"OLD VERSION")
        new_exe_path.write_bytes(b"NEW VERSION")

        expected_hash = hashlib.sha256(b"NEW VERSION").hexdigest()
        manifest = {
            "schema": 1,
            "platform": "windows",
            "filename": "radmehr_os.exe",
            "version": "2.0.0",
            "sha256": expected_hash,
            "size": new_exe_path.stat().st_size
        }

        manifest = json.dumps(manifest)
        manifest_path.write_text(manifest)
        test_private_key = Ed25519PrivateKey.generate()
        signature = test_private_key.sign(manifest_path.read_bytes())
        signature_path.write_bytes(signature)

        test_public_key = test_private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        new_exe_path.write_bytes(b"BAD")
        args = [
            "windows_updater.py",
            str(exe_path),
            str(new_exe_path),
            str(os.getpid()),
            str(manifest_path),
            str(signature_path),
            "1.2.4"
        ]
        with (
            patch("rus_security.PUBLIC_KEY", test_public_key),
            patch.object(sys, "argv", args),
            patch(f"{__name__}.wait_for_exit") as mock_wait,
            patch(f"{__name__}.backup_current_version") as mock_backup,
            patch(f"{__name__}.replace_exe") as mock_replace,
            patch(f"{__name__}.restart_radmehr_os") as mock_restart
        ):
            try:
                main()
            except ValueError as error:
                print("Invalid file size test passed!")
            else:
                raise AssertionError
            mock_wait.assert_not_called()
            mock_backup.assert_not_called()
            mock_replace.assert_not_called()
            mock_restart.assert_not_called()
        assert exe_path.read_bytes() == b"OLD VERSION"

def main():
    exe_path = Path(sys.argv[1])
    new_exe_path = Path(sys.argv[2])
    pid = int(sys.argv[3])
    manifest_path = Path(sys.argv[4])
    signature_path = Path(sys.argv[5])
    current_version = sys.argv[6]
    if not exe_path.is_file():
        raise FileNotFoundError("Current EXE not found!")

    if not new_exe_path.is_file():
        raise FileNotFoundError("New EXE not found!")

    if exe_path.samefile(new_exe_path):
        raise ValueError("Update file cannot be the current EXE!")
    manifest_bytes = manifest_path.read_bytes()
    signature_bytes = signature_path.read_bytes()
    manifest = verify_manifest(manifest_bytes, signature_bytes)
    verify_version(manifest, current_version)
    verify_file(new_exe_path, manifest)
    expected_hash = manifest["sha256"]
    wait_for_exit(pid)
    backup_path = backup_current_version(exe_path)
    replace_exe(new_exe_path, exe_path, expected_hash)

    try:
        restart_radmehr_os(exe_path)
    except Exception:
        rollback(backup_path, exe_path)
        raise
def restart_radmehr_os(exe_path):
    exe_path = Path(exe_path).resolve()
    env = os.environ.copy()
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"

    return subprocess.Popen(
        [str(exe_path)],
        cwd=str(exe_path.parent),
        creationflags=subprocess.CREATE_NEW_CONSOLE,
        env=env
    )

if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test_backup()
        test_replace()
        test_rollback()
        test_invalid_checksum()
        test_retry()
        test_restart_failure()
        test_retry_timeout()
        test_invalid_signature()
        test_tampered_manifest()
        test_tampered_exe()
        test_downgrade()
        test_replay()
        test_successful_update()
        test_invalid_file_size()

    elif len(sys.argv) == 7:
        main()

    else:
        print("Invalid installer arguments!")
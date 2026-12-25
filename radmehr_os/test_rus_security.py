from pathlib import Path
from rus_security import verify_release
from cryptography.exceptions import InvalidSignature
import json
import shutil
import tempfile

def main():
    release_dir = Path("dist/RUS-New-Version")

    manifest_bytes = (release_dir / "manifest.json").read_bytes()
    signature = (release_dir / "manifest.sig").read_bytes()

    test_Security(release_dir, manifest_bytes, signature)
    Invalid_Signature_Test(release_dir, manifest_bytes, signature)
    Tampered_Manifest_Test(release_dir, manifest_bytes, signature)
    Tampered_EXE_Test(release_dir, manifest_bytes, signature)
    Downgrade_Test(release_dir, manifest_bytes, signature)
    Replay_Test(release_dir, manifest_bytes, signature)

def test_Security(release_dir, manifest_bytes, signature):

    manifest = verify_release(
        release_dir / "radmehr_os.exe",
        manifest_bytes,
        signature,
        "1.2.4"
    )

    print("Verified version:", manifest["version"])

    print("RUS Security Test: PASSED!")

def Invalid_Signature_Test(release_dir, manifest_bytes, signature):
    fake_signature = bytearray(signature)
    fake_signature[0] ^= 1
    fake_signature = bytes(fake_signature)
    try:
        verify_release(
            release_dir / "radmehr_os.exe",
            manifest_bytes,
            fake_signature,
            "1.2.4"
        )
    except InvalidSignature:
        print("Invalid Signature Test: PASSED!")
    else:
        raise AssertionError("Invalid Signature Test: FAILED!")

def Tampered_Manifest_Test(release_dir, manifest_bytes, signature):
    manifest = json.loads(manifest_bytes)
    manifest["version"] = "9.9.9"
    manifest = json.dumps(manifest).encode()
    try:
        verify_release(
            release_dir / "radmehr_os.exe",
            manifest,
            signature,
            "1.2.4"
        )
    except InvalidSignature:
        print("Tampered Manifest Test: PASSED!")
    else:
        raise AssertionError("Tampered Manifest Test: FAILED!")

def Tampered_EXE_Test(release_dir, manifest_bytes, signature):
    with tempfile.TemporaryDirectory() as temp_dir:
        fake_exe = Path(temp_dir) / "radmehr_os.exe"
        shutil.copy2(release_dir / "radmehr_os.exe", fake_exe)
        with fake_exe.open("r+b") as f:
            first_byte = f.read(1)
            modified_byte = bytes([first_byte[0] ^ 1])
            f.seek(0)
            f.write(modified_byte)
        try:
            verify_release(
                fake_exe,
                manifest_bytes,
                signature,
                "1.2.4"
            )
        except ValueError as e:
            if str(e) != "SHA-256 mismatch!":
                raise
            print("Tampered EXE Test: PASSED!")
        else:
            raise AssertionError("Tampered EXE Test: FAILED!")

def Downgrade_Test(release_dir, manifest_bytes, signature):
    try:
        verify_release(
            release_dir / "radmehr_os.exe",
            manifest_bytes,
            signature,
            "1.2.7"
        )
    except ValueError as e:
        if str(e) != "Downgrade or replay detected!":
            raise
        print("Downgrade Test: PASSED!")
    else:
        raise AssertionError("Downgrade Test: FAILED!")

def Replay_Test(release_dir, manifest_bytes, signature):
    try:
        verify_release(
            release_dir / "radmehr_os.exe",
            manifest_bytes,
            signature,
            "1.2.6"
        )
    except ValueError as e:
        if str(e) != "Downgrade or replay detected!":
            raise
        print("Replay Test: PASSED!")
    else:
        raise AssertionError("Replay Test: FAILED!")

if __name__ == "__main__":
    main()
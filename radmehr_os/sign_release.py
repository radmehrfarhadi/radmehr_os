from pathlib import Path
from getpass import getpass
from cryptography.hazmat.primitives import serialization
import hashlib
import json

private_path = Path.home() / "RadmehrOS-Signing" / "private_key.pem"
private_key_bytes = private_path.read_bytes()

password = getpass("Enter signing key password: ").encode("utf-8")

private_key = serialization.load_pem_private_key(
    private_key_bytes,
    password=password
)
exe_path = Path("dist/RUS-New-Version/radmehr_os.exe")
byte_exe_path = exe_path.read_bytes()
exe_hash = hashlib.sha256(byte_exe_path).hexdigest()
version = Path("radmehr_os/version.txt").read_text().strip()
manifest = {"version": version, "filename": exe_path.name, "sha256": exe_hash, "schema": 1, "platform": "windows", "size": exe_path.stat().st_size}
manifest_bytes = json.dumps(manifest, sort_keys=True).encode("utf-8")
signature = private_key.sign(manifest_bytes)
(exe_path.parent / "manifest.json").write_bytes(manifest_bytes)
(exe_path.parent / "manifest.sig").write_bytes(signature)
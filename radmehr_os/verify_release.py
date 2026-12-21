from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
import hashlib
import json
public_path = Path.home() / "RadmehrOS-Signing" / "public_key.pem"
public_key_bytes = public_path.read_bytes()

public_key = serialization.load_pem_public_key(public_key_bytes)
manifest_bytes = Path("dist/manifest.json").read_bytes()
signature = Path("dist/manifest.sig").read_bytes()
try:
    public_key.verify(signature, manifest_bytes)
except InvalidSignature:
    print("WARNING: Invalid digital signature!")
    raise SystemExit(1)
print("Signature is valid!")

manifest = json.loads(manifest_bytes)
expected_hash = manifest["sha256"]
exe_path = Path("dist/radmehr_os.exe")

actual_hash = hashlib.sha256(exe_path.read_bytes()).hexdigest()

if actual_hash != expected_hash:
    print("WARNING: EXE integrity check failed!")
    raise SystemExit(1)

print("EXE integrity verified!")
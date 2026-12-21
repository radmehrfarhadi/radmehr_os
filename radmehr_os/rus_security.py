from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
import hashlib
import json
from pathlib import Path
import re

PUBLIC_KEY = b"""-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEAbBUXQMGF/kxziZYOfafuuca1kePng/DrY3BCMNWxmpc=
-----END PUBLIC KEY-----"""

def verify_manifest(manifest_bytes, signature):
    public_key = serialization.load_pem_public_key(PUBLIC_KEY)
    public_key.verify(signature, manifest_bytes)

    manifest = json.loads(manifest_bytes)
    validate_manifest(manifest)

    return manifest

def validate_manifest(manifest):
    if not isinstance(manifest, dict):
        raise ValueError("Invalid manifest!")

    if type(manifest.get("schema")) is not int or manifest["schema"] != 1:
        raise ValueError("Unsupported manifest schema!")

    if manifest.get("platform") != "windows":
        raise ValueError("Unsupported platform!")

    if manifest.get("filename") != "radmehr_os.exe":
        raise ValueError("Invalid filename!")

    size = manifest.get("size")

    if type(size) is not int or size <= 0:
        raise ValueError("Invalid file size!")

    sha256 = manifest.get("sha256")

    if not isinstance(sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", sha256):
        raise ValueError("Invalid SHA-256 hash!")

    version = manifest.get("version")

    if not isinstance(version, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("Invalid version format!")

def parse_version(version):
    return tuple(map(int, version.split(".")))

def verify_version(manifest, current_version):
    tuple_current_version = parse_version(current_version)
    tuple_manifest_version = parse_version(manifest["version"])
    if tuple_manifest_version <= tuple_current_version:
        raise ValueError("Downgrade or replay detected!")

def verify_file(exe_path, manifest):
    exe_path = Path(exe_path)

    if exe_path.stat().st_size != manifest["size"]:
        raise ValueError("File size mismatch!")

    with exe_path.open("rb") as file:
        actual_hash = hashlib.file_digest(file, "sha256").hexdigest()

    if actual_hash != manifest["sha256"]:
        raise ValueError("SHA-256 mismatch!")

def verify_release(exe_path, manifest_bytes, signature, current_version):
    manifest = verify_manifest(manifest_bytes, signature)
    verify_version(manifest, current_version)
    verify_file(exe_path, manifest)
    return manifest


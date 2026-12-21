from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from getpass import getpass
from pathlib import Path

private_key = Ed25519PrivateKey.generate()
public_key = private_key.public_key()
byte_public_key = public_key.public_bytes(encoding=serialization.Encoding.PEM, format=serialization.PublicFormat.SubjectPublicKeyInfo)
password = getpass("Enter signing key password: ").encode("utf-8")
byte_private_key = private_key.private_bytes(encoding=serialization.Encoding.PEM, format=serialization.PrivateFormat.PKCS8, encryption_algorithm=serialization.BestAvailableEncryption(password))
key_dir = Path.home() / "RadmehrOS-Signing"
key_dir.mkdir(exist_ok=True)
private_path = key_dir / "private_key.pem"
public_path = key_dir / "public_key.pem"

if private_path.exists() or public_path.exists():
    raise FileExistsError("Signing keys already exist!")

with open(private_path, "xb") as file:
    file.write(byte_private_key)

with open(public_path, "xb") as file:
    file.write(byte_public_key)
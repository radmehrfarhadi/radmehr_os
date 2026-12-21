from pathlib import Path
from rus_security import verify_release

manifest_bytes = Path("dist/manifest.json").read_bytes()
signature = Path("dist/manifest.sig").read_bytes()

manifest = verify_release(
    "dist/radmehr_os.exe",
    manifest_bytes,
    signature,
    "1.2.4"
)

print("RUS Security Test: PASSED!")
print("Verified version:", manifest["version"])
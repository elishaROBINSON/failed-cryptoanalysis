"""Check each study's evidence manifest and run its offline verifier."""

from hashlib import sha256
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
STUDIES = ("ranking-and-work", "finite-source-entropy", "frozen-votes")


def verify_evidence(directory):
    manifest = directory / "SHA256SUMS"
    listed = set()
    for line in manifest.read_text().splitlines():
        digest, name = line.split("  ")
        if name != Path(name).name or name in listed:
            raise ValueError(f"Invalid evidence entry {name}")
        if sha256((directory / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch for {directory.parent.name}/{name}")
        listed.add(name)
    actual = {p.name for p in directory.iterdir() if p.is_file() and p != manifest}
    if listed != actual:
        raise ValueError(f"Incomplete evidence manifest in {directory.parent.name}")


if __name__ == "__main__":
    subprocess.run([sys.executable, "-B", ROOT / "scripts" / "verify.py"], check=True)
    for name in STUDIES:
        study = ROOT / "studies" / name
        verify_evidence(study / "evidence")
        print(f"\n{name}", flush=True)
        subprocess.run([sys.executable, "-B", study / "verify.py"], check=True)
    verify_evidence(ROOT / "studies" / "review-notes" / "evidence")
    print("\nSupplementary experiment notes: evidence checksum verified.")

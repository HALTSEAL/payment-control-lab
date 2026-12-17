"""Compare the standalone authority study with its published release bytes."""
from pathlib import Path
from subprocess import check_output

from verify_release import archive_files, sha256

ROOT = Path(__file__).resolve().parents[1] / "research" / "authority"
EDITION = "authority-v0.3.0"
DIGEST = "f2e0e1730e9b80f17c27a0bc146a85c2ede4860f5758b8423e1f15b6d82986dd"


def main() -> None:
    release = ROOT / "releases"
    bundle = release / f"{EDITION}.zip"
    if sha256(bundle.read_bytes()) != DIGEST:
        raise SystemExit(f"The published {EDITION} ZIP has changed.")
    if f"{DIGEST}  {bundle.name}" not in (release / "SHA256SUMS").read_text("utf-8").splitlines():
        raise SystemExit(f"The checksum inventory does not identify {bundle.name}.")

    # Check every tracked source byte, including the study's own SHA256SUMS.
    # Read entries in memory so nothing from the archive needs to be extracted.
    tracked = check_output(["git", "ls-files", "-z", "--", "."], cwd=ROOT).decode().split("\0")
    expected = {
        f"{EDITION}/{name}": (ROOT / name).read_bytes()
        for name in tracked if name and not name.startswith("releases/")
    }
    supplied = archive_files(bundle)
    mismatches = sorted(
        name for name in expected.keys() | supplied.keys()
        if expected.get(name) != supplied.get(name)
    )
    if mismatches:
        raise SystemExit("Research ZIP differs from the checkout: " + ", ".join(mismatches))
    print(f"{EDITION} verified. SHA-256 {DIGEST}. All {len(expected)} files match.")


if __name__ == "__main__":
    main()

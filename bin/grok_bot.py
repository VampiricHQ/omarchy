"""Verify and export Grok Bot artwork without touching desktop or account settings."""
import argparse
import hashlib
import shutil
import sys
import tempfile
from pathlib import Path

NAMES = ("dot", "admin", "clients", "studio", "content", "support", "coach", "hobbies",
         "chief-of-staff", "drill", "study", "talk", "goal")
FORMATS = ("png", "gif", "svg")


def verified_files(root):
    """Only materialize verified, regular files inside the pack."""
    manifest = Path("SHA256SUMS")
    if (root / manifest).is_symlink():
        raise ValueError(f"Linked manifest in {root}")
    files = {manifest}
    for line in (root / manifest).read_text().splitlines():
        expected, sep, name = line.partition("  ")
        relative = Path(name)
        file = root / relative
        if (not sep or relative.is_absolute() or ".." in relative.parts or relative in files
                or file.is_symlink() or file.resolve() != root.resolve() / relative
                or not file.is_file()):
            raise ValueError(f"Missing or invalid file in {root}: {name!r}")
        with file.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"Checksum mismatch for {file}")
        files.add(relative)
    for name in NAMES:
        for ext in FORMATS:
            if Path(f"{name}.{ext}") not in files:
                raise ValueError(f"Missing {name}.{ext} in {root / manifest}")
    return sorted(files)


def main(theme, command, bundled):
    cli = f"{command} grok-bot"
    parser = argparse.ArgumentParser(prog=cli, description=__doc__)
    actions = parser.add_subparsers(dest="action")
    actions.add_parser("list", help="List portrait names and upload instructions (default).")
    actions.add_parser("verify", help="Check the artwork against SHA256SUMS.")
    path = actions.add_parser("path", help="Print the folder or one image path.")
    path.add_argument("name", nargs="?", type=str.lower, choices=NAMES)
    path.add_argument("format", nargs="?", type=str.lower, choices=FORMATS, default="png")
    restore = actions.add_parser("restore", help="Copy to a new folder, by default in Downloads.")
    restore.add_argument("destination", type=Path, nargs="?")
    restore.add_argument("--from", dest="source", type=Path, help="Use a separate pack with SHA256SUMS.")
    actions.add_parser("prompt", help="Print a recovery prompt for an agent.")
    args = parser.parse_args()
    if args.action == "prompt":
        print(f"Run `{cli} verify`, then `{cli} restore` if verification succeeds. "
              "Tell me the new folder and which PNG to upload for each title. "
              "Keep existing files, accounts and desktop settings unchanged.")
        return

    home = Path.home()
    installed = home / ".config/omarchy/themes" / theme.lower() / "grok-bot"
    backup = home / "Documents" / f"{theme} Branding/Grok Bot/Omarchy"
    root = next((p for p in (bundled, installed, backup) if p.is_dir()), None)
    if args.action == "restore" and args.source:
        root = args.source.expanduser().absolute()
    if root is None:
        raise ValueError(f"No {theme} pack found. Run the command from a full theme checkout.")
    if root == backup:
        print(f"Using the backup at {backup}", file=sys.stderr)
    files = verified_files(root)
    if args.action == "path":
        print(root / f"{args.name}.{args.format}" if args.name else root)
        return
    if args.action == "verify":
        print(f"Verified {len(files) - 1} files in {root}")
        return
    if args.action == "restore":
        if args.destination is None:
            downloads = home / "Downloads"
            downloads.mkdir(exist_ok=True)
            dest = Path(tempfile.mkdtemp(dir=downloads, prefix=f"{theme}-Grok-Bot-"))
        else:
            dest = args.destination.expanduser().absolute()
            try:
                dest.mkdir(mode=0o700, parents=True, exist_ok=False)
            except FileExistsError:
                raise ValueError(f"Choose a new folder. Keeping {dest} unchanged.") from None
        for relative in files:
            out = dest / relative
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / relative, out)
        verified_files(dest)
        print(f"Restored and verified {dest}")
    else:
        print(root)
        print("  ".join(NAMES))
        print(f"Try `{cli} path dot` or `{cli} restore`.")
    print("In Grok Bot, choose the profile picture → Upload → 256 px PNG → minimum zoom → Set avatar.")
    print("Use PNG for activity animations, GIF for a continuous loop or SVG for editing.")


if __name__ == "__main__":
    try:
        main("Vampiric", "vampiric-theme", Path(__file__).resolve().parents[1] / "grok-bot")
    except (OSError, ValueError) as error:
        sys.exit(str(error))

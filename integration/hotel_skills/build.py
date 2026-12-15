"""Build a local Workbench draft from a full two-agent Markdown directory."""

import argparse
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

AGENTS = ("property", "casualty")
SKILL = "hotel-investigation"
NOTES = Path(__file__).resolve().parent / "notes"


def build(baseline: Path) -> bytes:
    """Preserve the baseline bytes and add one investigation method per agent."""
    files = {}
    if baseline.is_symlink() or not baseline.is_dir():
        raise ValueError("Choose a skills directory")
    for path in baseline.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Use a baseline without symbolic links: {path}")
        if path.is_dir() or path.name == ".DS_Store":
            continue
        name = path.relative_to(baseline).as_posix()
        parts = name.split("/")
        if not path.is_file():
            raise ValueError(f"Expected a regular file: {name}")
        if name != "README.md" and not (
            parts[0] in AGENTS
            and "\\" not in name
            and (
                parts[2:] == ["SKILL.md"]
                or (len(parts) == 4 and parts[2] == "references" and name.endswith(".md"))
            )
        ):
            raise ValueError(f"Unexpected file in skills folder: {name}")
        if len(parts) > 1 and parts[1].casefold() == SKILL:
            raise ValueError(f"Reconcile the existing {SKILL} before building a draft")
        files[name] = path.read_bytes()
    for agent in AGENTS:
        if f"{agent}/recording-findings/SKILL.md" not in files:
            raise ValueError(f"Missing {agent}/recording-findings in baseline")
        name = f"{agent}/{SKILL}/SKILL.md"
        files[name] = (NOTES / name).read_bytes()
    if len(files) > 500 or sum(map(len, files.values())) > 5 * 1024**2:
        raise ValueError("Combined draft exceeds Workbench archive limits")

    out = BytesIO()
    with ZipFile(out, "w") as archive:
        for name, content in sorted(files.items()):
            archive.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path, help="New ZIP outside the baseline")
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(args.baseline.resolve()):
        parser.error("Write the draft outside the baseline folder")
    try:
        draft = build(args.baseline)
        with args.output.open("xb") as target:
            target.write(draft)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Wrote local draft to {args.output}")

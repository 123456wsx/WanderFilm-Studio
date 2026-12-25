#!/usr/bin/env python3

import argparse
import shutil
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
SOURCE_ROOT = REPO_ROOT / "skills"


def available_skills():
    return sorted(
        path.name
        for path in SOURCE_ROOT.iterdir()
        if path.is_dir() and (path / "SKILL.md").is_file()
    )


def install(name, destination, force=False):
    source = SOURCE_ROOT / name
    target = destination / name
    if not source.is_dir():
        raise SystemExit(f"Unknown skill: {name}")
    if target.exists():
        if not force:
            raise SystemExit(
                f"{target} already exists. Use --force to replace it."
            )
        shutil.rmtree(target)
    destination.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, target)
    print(f"Installed {name} -> {target}")


def main():
    choices = available_skills()
    parser = argparse.ArgumentParser(description="Install video editing Skills.")
    parser.add_argument("skills", nargs="*", metavar="SKILL")
    parser.add_argument("--all", action="store_true", dest="install_all")
    parser.add_argument(
        "--destination",
        type=Path,
        default=Path.home() / ".codex" / "skills",
    )
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    if args.install_all and args.skills:
        parser.error("Use either named skills or --all, not both.")
    selected = choices if args.install_all else args.skills
    if not selected:
        parser.error("Name at least one skill or use --all.")
    unknown = sorted(set(selected) - set(choices))
    if unknown:
        parser.error(
            f"Unknown skill(s): {', '.join(unknown)}. "
            f"Available: {', '.join(choices)}"
        )

    for name in selected:
        install(name, args.destination.expanduser(), args.force)


if __name__ == "__main__":
    main()

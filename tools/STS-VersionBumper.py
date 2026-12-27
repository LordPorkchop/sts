import argparse
from pathlib import Path
import re
import sys
import tomlkit
from typing import Literal

# Allow running this script directly from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.sts.core.utils import pad_text


def parse_version(version: str) -> tuple[int, int, int, str | None]:
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)([a-z])?", version)

    if not match:
        raise ValueError(f"Invalid version format: {version!r}")

    major, minor, build, fix = match.groups()
    return int(major), int(minor), int(build), fix


def bump(
    version: str, bump_part: Literal["M", "m", "b", "f"], reset_lower: bool = True
) -> str:
    major, minor, build, fix = parse_version(version)
    match bump_part:
        case "M":
            major += 1
            if reset_lower:
                minor, build, fix = 0, 0, None
        case "m":
            minor += 1
            if reset_lower:
                build, fix = 0, None
        case "b":
            build += 1
            if reset_lower:
                fix = None
        case "f":
            fix = chr(ord(fix) + 1) if fix else "a"
    return f"{major}.{minor}.{build}{fix or ''}"


def read_version_from_toml(toml_path: Path) -> str:
    if toml_path.exists():
        with toml_path.open("rb") as file:
            data = tomlkit.load(file)
        return data["project"]["version"]
    else:
        raise FileNotFoundError


def main():
    print(pad_text("STS Version Bumper", 45, "center", "#", spacing=1))

    parser = argparse.ArgumentParser()

    group = parser.add_mutually_exclusive_group()
    group.add_argument("-M", "--major", action="store_true")
    group.add_argument("-m", "--minor", action="store_true")
    group.add_argument("-b", "--build", action="store_true")
    group.add_argument("-f", "--fix", action="store_true")

    parser.add_argument("-nc", "--no-confirmation", action="store_true", required=False)

    parser.add_argument("-nr", "--no-lower-reset", action="store_true", required=False)

    args = parser.parse_args()

    pyproject_path = Path(__file__).resolve().parent.parent / "pyproject.toml"
    print(f"Expecting '{pyproject_path}':")
    if pyproject_path.exists():
        print("  OK")
    else:
        print("  FAILED: not found")
        sys.exit(1)

    print(f"Reading '{pyproject_path}':")
    try:
        version = read_version_from_toml(pyproject_path)
    except KeyError:
        print("  FAILED: file does not contain version")
        sys.exit(1)
    except Exception as e:
        print(f"  FAILED: {e}")
        sys.exit(1)
    else:
        print(f"  OK: detected {version}")

    if args.major:
        to_bump = "M"
    elif args.minor:
        to_bump = "m"
    elif args.fix:
        to_bump = "f"
    else:
        to_bump = "b"

    new = bump(version, to_bump, reset_lower=not args.no_lower_reset)

    if input(f"Bump STS version {version} -> {new}? [y/N] ").lower() == "y":
        print("Applying change:")
        try:
            with pyproject_path.open("rb") as file:
                data = tomlkit.load(file)
            data["project"]["version"] = new

            with pyproject_path.open("wb") as file:
                file.write(tomlkit.dumps(data).encode("utf-8"))

        except Exception as e:
            print(f"  FAILED: {e}")
        else:
            print("  OK")
    else:
        raise KeyboardInterrupt


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(pad_text("Aborted", 45, "center", "#", spacing=1))
        sys.exit(0)
    except:
        print(pad_text("FAILED", 45, "center", "#", spacing=1))
    else:
        print(pad_text("FINISHED", 45, "center", "#", spacing=1))

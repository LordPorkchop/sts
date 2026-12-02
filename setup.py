import json
from pathlib import Path
import subprocess
import sys
from typing import Any
import urllib.request


def retrieve_config_file(download_config_from_repo, cwd) -> Path:
    print("Searching for config file...")
    config_path = cwd / "src" / "config.json"
    if config_path.exists():
        print("  Found")
    else:
        print("  NOT FOUND")
        print("Attempting config download from GitHub...")
        try:
            new_config_path = cwd / "temp_config.json"
            download_config_from_repo(new_config_path)
        except Exception as e:
            print("  FAILED", e)
            sys.exit(1)
        else:
            config_path = new_config_path
            print("  Done")
    return config_path


def download_config_from_repo(fp_out: Path) -> None:
    urllib.request.urlretrieve(
        url="https://raw.githubusercontent.com/LordPorkchop/sts/refs/heads/main/src/config.json",
        filename=fp_out,
    )


def get_requirements(config_path) -> dict[str, Any]:
    print("Reading setup instructions from config...")
    with open(config_path, "r") as file:
        config: dict[str, Any] = json.load(file)
    setup_config = config.get("setup", {})
    if not setup_config:
        print("  ERROR: no instructions found")
        sys.exit(1)
    else:
        print("  Done")

    python_version = setup_config.get("pythonVersion")
    if python_version is None:
        print("WARNING: No python version specified, assuming 3.13.17")
        python_version = "3.13.17"
    python_version = f"Python {python_version}"

    deps = setup_config.get("requirements")
    if deps is None:
        print("ERROR: couldn't find requirements")
        sys.exit(1)

    return {"python": python_version, "deps": deps}


def check_venv(cwd, python_version) -> bool:
    print("Checking for virtual environment...")
    venv_path = cwd / ".venv"
    if venv_path.exists() and venv_path.is_dir():
        print("  Virtual environment found")
        print("  Checking virtual environment version...")
        venv_cfg_path = venv_path / "pyvenv.cfg"
        if not venv_cfg_path.exists():
            print(
                "    ERROR: couldn't find virtual environment configuration file @",
                venv_cfg_path,
            )
            return False
        else:
            try:
                with open(venv_cfg_path, "r") as file:
                    for line in file.readlines():
                        if line.startswith("version"):
                            version_line = line
                            break
                venv_version = "Python " + version_line.split("=")[-1].strip()
            except Exception as e:
                print(
                    "  FAILED: couldn't read virtual environment configuration file:", e
                )
                return False
            else:
                print("  Virtual environment has", venv_version, "installed")
                if venv_version == python_version:
                    print(
                        "    Virtual environment python version matches required version"
                    )
                    return True
                else:
                    print(
                        "    WARNING: Virtual environment python version does not match required version"
                    )
                    return False
    else:
        return False


def get_python_versions() -> list[str]:
    print("Checking installed python version(s)...")
    try:
        version_list_raw = subprocess.run(
            ["py", "--list"], capture_output=True, text=True, check=True
        ).stdout
    except subprocess.CalledProcessError:
        print("  ERROR: could not fetch installed python versions")
    else:
        versions = []
        for line in version_list_raw.splitlines():
            line = line.strip()
            line_parts = line.split("   ")
            version_raw = line_parts[-1]
            version_parts = version_raw.split("(")
            version_bare = version_parts[0]
            version = version_bare.strip()
            versions.append(version)
        print(" Found installed versions:")
        for v in versions:
            print("   ", v)
    return versions


def check_and_install_python(python_version, versions) -> None:
    if python_version in versions:
        print(python_version, "is installed")
    else:
        print("  WARNING:", python_version, "is missing!")
        if input("    Install " + python_version + " now? [Y/n] ").lower() != "n":
            print("      Installing", python_version, "...")
            try:
                subprocess.run(
                    ["py", "install", "3.13.17"],
                    capture_output=True,
                    text=True,
                    check=True,
                )
            except subprocess.CalledProcessError:
                print("        FAILED")
                sys.exit(1)
            else:
                print("        Successfully installed", python_version)
        else:
            print("Installation aborted")
            sys.exit(3)


def make_venv(cwd: Path, python_version: str):
    print("Creating virtual environment...")
    try:
        python_version_cmd = python_version.lower().replace(" ", "")
        subprocess.run(
            [python_version_cmd, "-m", "venv", ".venv"],
            cwd=cwd,
            check=True,
            capture_output=True,
        )
    except subprocess.CalledProcessError:
        print("  FAILED")
        sys.exit(1)
    else:
        print("  Done")


def install_deps_in_venv(venv_fp: Path, deps: list[str]) -> None:
    print("Installing project dependencies...")
    try:
        python = venv_fp / (
            "Scripts/python.exe" if sys.platform == "win32" else "bin/python"
        )
        proc = subprocess.run(
            [str(python), "-m", "pip", "install", *deps],
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError:
        print("  Failed to install dependencies")
        sys.exit(1)
    else:
        print("  Dependencies installed successfully")


def main():
    print("#### STS Setup Utility v1 ###")

    cwd = Path(__file__).parent
    config_path = retrieve_config_file(download_config_from_repo, cwd)

    reqs = get_requirements(config_path)
    python_version = reqs["python"]
    deps = reqs["deps"]

    venv_good = check_venv(cwd, python_version)
    if not venv_good:
        versions = get_python_versions()
        check_and_install_python(python_version, versions)
        make_venv(cwd, python_version)

    install_deps_in_venv(cwd / ".venv", deps)

    if input("Install STS now? [Y/n] ").lower() != "n":
        # To be implented
        print(
            "  The installation process is not finally implemented. Please visit `https://github.com/LordPorkchop/sts` and install manually."
        )
        sys.exit(0)

    print("#### SETUP COMPLETED ####")


if __name__ == "__main__":
    main()
else:
    raise ImportError

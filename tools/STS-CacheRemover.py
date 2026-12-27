import os
from pathlib import Path
import shutil
import sys

# Allow running this script directly from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.sts.core.utils import pad_text


def find_py_caches(
    from_path: Path | str | os.PathLike, max_depth: int = 10
) -> list[Path]:
    from_path = Path(from_path).absolute()

    caches: set[Path] = set()
    to_scan: set[Path] = set()
    next_scan: set[Path] = set([from_path])

    n = 0
    while n < max_depth or max_depth < 1:
        if len(next_scan) == 0:
            break
        to_scan = next_scan.copy()
        next_scan.clear()
        for path in to_scan:
            for itm in os.listdir(path):
                subdir_path = path / itm
                if subdir_path.is_dir():
                    if itm == "__pycache__":
                        caches.add(subdir_path)
                    else:
                        next_scan.add(subdir_path)
        n += 1

    return list(caches)


def delete_file(fp: Path) -> bool:
    try:
        os.remove(fp.absolute())
    except:
        return False
    else:
        return True


def delete_folder(fp: Path) -> bool:
    try:
        shutil.rmtree(fp.absolute())
    except:
        return False
    else:
        return True


def main(): ...


if __name__ == "__main__":
    print(pad_text("STS Pycache Clearer", 45, spacing=2))

    sts_root_path = Path(__file__).parent.parent
    print(f"Searching for pycaches in `{sts_root_path}`...")

    caches = find_py_caches(sts_root_path)
    caches_amount = len(caches)

    print(f"  Found {caches_amount} pycaches.")
    if input(f"Delete {caches_amount} items? [y/N] ").lower() == "y":
        done = 0
        for idx, itm in enumerate(caches):
            print(f"  [{idx + 1}/{caches_amount}] Deleting `{itm}`...", end=" ")
            if delete_folder(itm):
                done += 1
                print("ok")
            else:
                print("FAIL")

        print(f"Done, completed {done} of {caches_amount}")
    else:
        print("Aborted")

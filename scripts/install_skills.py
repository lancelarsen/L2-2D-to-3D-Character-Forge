"""Install the companion skills beside the orchestrator, preserving local edits."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RECEIPT = ".l2-installed.json"
FILES = ("SKILL.md", "agents/openai.yaml")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def install(destination, source=ROOT / "skills"):
    queue = []
    for folder in sorted(source.glob("l2-*")):
        target = destination / folder.name
        if not folder.is_dir() or folder.is_symlink() or target.is_symlink():
            raise ValueError(f"Unsafe path for {folder.name}")
        hashes = {name: digest(folder / name) for name in FILES}
        if target.exists():
            if not target.is_dir() or target.resolve() != destination.resolve() / folder.name:
                raise ValueError(f"Unexpected location: {target}")
            receipt = target / RECEIPT
            if not receipt.is_file() or receipt.is_symlink():
                raise ValueError(f"Existing unmanaged skill: {target}")
            previous = json.loads(receipt.read_text(encoding="utf-8"))
            for name in FILES:
                file = target / name
                if (not file.is_file() or file.is_symlink() or file.resolve() != target.resolve() / name
                        or digest(file) not in (previous.get(name), hashes[name])):
                    raise ValueError(f"Local changes in {file}. Reconcile them before updating.")
            if previous == hashes:
                continue
        queue.append((folder, target, hashes))
    destination.mkdir(parents=True, exist_ok=True)
    for folder, target, hashes in queue:
        with tempfile.TemporaryDirectory(dir=destination) as temp:
            stage = Path(temp) / folder.name
            (stage / "agents").mkdir(parents=True)
            for name in FILES:
                shutil.copyfile(folder / name, stage / name)
            (stage / RECEIPT).write_text(json.dumps(hashes), encoding="utf-8")
            if target.exists():
                for name in (*FILES, RECEIPT):
                    (stage / name).replace(target / name)
            else:
                stage.rename(target)
        print(f"Installed {target.name}")
    return len(queue)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, default=ROOT.parent,
                        help="Skills directory containing the orchestrator")
    args = parser.parse_args()
    try:
        print(f"{install(args.destination)} skills updated")
    except (OSError, ValueError) as error:
        parser.error(str(error))

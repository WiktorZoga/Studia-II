"""Pobieranie danych do zagadek."""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request

FILES = {
    "plwiktionary_for_riddles.txt": "1YmjbU7gJSt65Unm_V-svuAaVMG2nR1uH",
    "zagadki_do_testow_clean.txt": "18wrF9VyESTvIT9Z_TqUd_2wV4lP2As3t",
    "plwiktionary_definitions_clean.txt": "1dCYKzdg6TihyckNM9Zxr1g9lWT1BzDXI",
    "superbazy_clean.txt": "1q6Ki5Y66gugM30oFcCtJj7ocMJymskSk",
}
NOTEBOOK = "https://github.com/OlimpiadaAI/I-OlimpiadaAI/blob/main/first_stage/riddles/zagadki.ipynb"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=Path("data/official"))
    p.add_argument("--with-bases", action="store_true", help="Dodatkowe ~44 MB form fleksyjnych")
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    manifest_path = args.output / "sources.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {
        "source_notebook": NOTEBOOK, "files": {}}
    for name, file_id in FILES.items():
        if name.startswith("superbazy") and not args.with_bases:
            continue
        url = f"https://drive.google.com/uc?export=download&id={file_id}"
        target = args.output / name
        if target.exists():
            content = target.read_bytes()
        else:
            with urllib.request.urlopen(url, timeout=120) as response:
                content = response.read()
            if b"<html" in content[:2000].lower() or b"<!doctype" in content[:2000].lower():
                raise RuntimeError(f"Serwer zwrócił HTML zamiast danych: {url}")
            content.decode("utf-8")
            with target.open("xb") as handle:
                handle.write(content)
        manifest["files"][name] = {"url": url, "bytes": len(content),
                                   "sha256": hashlib.sha256(content).hexdigest()}
        print(name, len(content), flush=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()

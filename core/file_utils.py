import json
from pathlib import Path
from datetime import datetime

base_dir = Path.cwd() / "data"
fat_dir = base_dir / "fat_tables"
blocks_dir = base_dir / "blocks"
papelera_dir = base_dir / "papelera"

for d in (base_dir, fat_dir, blocks_dir, papelera_dir):
    d.mkdir(parents=True, exist_ok=True)

def now_iso():
    return datetime.now().isoformat()

def read_json(path):
    p = Path(path)
    if not p.exists():
        return None
    with p.open("r", encoding="utf-8") as f:
        return json.load(f)

def write_json(path, data):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def delete_file(path):
    p = Path(path)
    if p.exists():
        p.unlink()

from core.file_utils import blocks_dir, write_json, read_json, delete_file
from pathlib import Path

blocks = 20
counter_path = Path("data/id_counter.json")

def _get_next_id():
    data = read_json(counter_path) or {"last": 0}
    data["last"] += 1
    write_json(counter_path, data)
    return f"block_{data['last']:04d}.json"

def dividir_en_bloques(texto):
    return [texto[i:i+blocks] for i in range(0, len(texto), blocks)]

def crear_bloques_from_text(texto):
    bloques = dividir_en_bloques(texto)
    first_filename = None
    prev_filename = None

    for i, contenido in enumerate(bloques):
        filename = _get_next_id()
        path = blocks_dir / filename
        eof = (i == len(bloques) - 1)
        block_data = {"datos": contenido, "siguiente": None, "eof": eof}
        write_json(path, block_data)

        if prev_filename:
            prev_path = blocks_dir / prev_filename
            prev_data = read_json(prev_path)
            prev_data["siguiente"] = filename
            write_json(prev_path, prev_data)
        else:
            first_filename = filename

        prev_filename = filename

    return first_filename

def leer_bloques_chain(first_filename):
    contenido = []
    if not first_filename:
        return ""
    current = blocks_dir / first_filename
    while current.exists():
        data = read_json(current)
        contenido.append(data.get("datos", ""))
        if data.get("eof", False):
            break
        siguiente = data.get("siguiente")
        if not siguiente:
            break
        current = blocks_dir / siguiente
    return "".join(contenido)

def eliminar_bloques_chain(first_filename):
    if not first_filename:
        return
    current = blocks_dir / first_filename
    visited = set()
    while current.exists() and current.name not in visited:
        visited.add(current.name)
        data = read_json(current)
        siguiente = data.get("siguiente")
        delete_file(current)
        if data.get("eof", False) or not siguiente:
            break
        current = blocks_dir / siguiente

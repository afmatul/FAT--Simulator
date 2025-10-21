from pathlib import Path
from core.file_utils import fat_dir, write_json, read_json, now_iso
from core.block_manager import crear_bloques_from_text, leer_bloques_chain, eliminar_bloques_chain
from core.file_utils import base_dir
from core.file_utils import read_json as read_json_fileutils

def fat_path_for(nombre):
    safe = f"{nombre}.json"
    return fat_dir / safe

def _admin_username():
    users_path = base_dir / "users.json"
    data = read_json_fileutils(users_path) or {}
    for uname, uinfo in data.items():
        if uinfo.get("es_admin"):
            return uname
    return "admin"

def crear_archivo(nombre, contenido, owner):
    first_block = crear_bloques_from_text(contenido)
    admin = _admin_username()
    permisos_iniciales = {
        "lectura": [owner, admin] if owner != admin else [admin],
        "escritura": [owner, admin] if owner != admin else [admin]
    }
    fat = {
        "nombre": nombre,
        "ruta": str(fat_path_for(nombre).name),
        "primer_bloque": first_block,
        "papelera": False,
        "tamaño": len(contenido),
        "fechas": {
            "creacion": now_iso(),
            "modificacion": None,
            "eliminacion": None
        },
        "owner": owner,
        "permisos": permisos_iniciales
    }
    write_json(fat_path_for(nombre), fat)
    return fat

def listar_archivos():
    results = []
    for p in fat_dir.glob("*.json"):
        fat = read_json(p)
        if fat and not fat.get("papelera", False):
            results.append(fat)
    return results

def listar_papelera():
    results = []
    for p in fat_dir.glob("*.json"):
        fat = read_json(p)
        if fat and fat.get("papelera", False):
            results.append(fat)
    return results

def obtener_fat(nombre):
    p = fat_path_for(nombre)
    return read_json(p) if p.exists() else None

def leer_archivo(nombre):
    fat = obtener_fat(nombre)
    if not fat:
        return None
    first = fat.get("primer_bloque")
    return leer_bloques_chain(first)

def modificar_archivo(nombre, nuevo_contenido, usuario_nombre):
    fat = obtener_fat(nombre)
    if not fat:
        return False, "Archivo no existe"
    old_first = fat.get("primer_bloque")
    new_first = crear_bloques_from_text(nuevo_contenido)
    fat["primer_bloque"] = new_first
    fat["tamaño"] = len(nuevo_contenido)
    fat["fechas"]["modificacion"] = now_iso()
    write_json(fat_path_for(nombre), fat)
    if old_first:
        eliminar_bloques_chain(old_first)
    return True, "Archivo modificado"

def eliminar_archivo(nombre, usuario_nombre):
    fat = obtener_fat(nombre)
    if not fat:
        return False, "No existe"
    fat["papelera"] = True
    fat["fechas"]["eliminacion"] = now_iso()
    write_json(fat_path_for(nombre), fat)
    return True, "Movido a papelera"

def recuperar_archivo(nombre, usuario_nombre):
    fat = obtener_fat(nombre)
    if not fat:
        return False, "No existe"
    fat["papelera"] = False
    fat["fechas"]["eliminacion"] = None
    write_json(fat_path_for(nombre), fat)
    return True, "Recuperado"

def vaciar_papelera():
    eliminados = 0
    for p in fat_dir.glob("*.json"):
        fat = read_json(p)
        if fat and fat.get("papelera", False):
            primer_bloque = fat.get("primer_bloque")
            if primer_bloque:
                eliminar_bloques_chain(primer_bloque)
            p.unlink(missing_ok=True)
            eliminados += 1
    return eliminados

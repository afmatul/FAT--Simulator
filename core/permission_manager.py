def verificar_permiso(usuario, accion, fat):
    if not usuario or not fat:
        return False

    nombre = usuario.get("nombre")
    es_admin = usuario.get("es_admin", False)
    owner = fat.get("owner")

    if es_admin:
        return True

    if nombre == owner:
        return accion in ("leer", "escribir", "eliminar", "recuperar")


    permisos = fat.get("permisos", {})
    lectura = permisos.get("lectura", [])
    escritura = permisos.get("escritura", [])

    if accion == "leer":
        return nombre in lectura or nombre in escritura
    if accion == "escribir":
        return nombre in escritura
    if accion == "eliminar":
        return False
    return False


def asignar_permiso(fat, tipo, usuario_nombre, actor_usuario):
    if not actor_usuario.get("es_admin", False):
        return False, "Solo el administrador puede asignar permisos."
    if tipo not in ("lectura", "escritura"):
        return False, "Tipo inválido."
    fat["permisos"].setdefault(tipo, [])
    if usuario_nombre not in fat["permisos"][tipo]:
        fat["permisos"][tipo].append(usuario_nombre)
    return True, f"Permiso de {tipo} otorgado a {usuario_nombre}."


def revocar_permiso(fat, tipo, usuario_nombre, actor_usuario):
    if not actor_usuario.get("es_admin", False):
        return False, "Solo el administrador puede revocar permisos."
    if tipo not in ("lectura", "escritura"):
        return False, "Tipo inválido."
    if usuario_nombre in fat.get("permisos", {}).get(tipo, []):
        fat["permisos"][tipo].remove(usuario_nombre)
    return True, f"Permiso de {tipo} revocado a {usuario_nombre}."

from core.file_utils import base_dir, read_json, write_json
from pathlib import Path

USERS_PATH = base_dir / "users.json"

class UserManager:
    def __init__(self):
        data = read_json(USERS_PATH)
        if not data:
            default = {
                "admin": {"nombre": "admin", "es_admin": True},
                "visitante": {"nombre": "visitante", "es_admin": False}
            }
            write_json(USERS_PATH, default)
            self.usuarios = default
        else:
            self.usuarios = data
        self.current_user = None

    def authenticate(self, username):
        user = self.usuarios.get(username)
        if user:
            self.current_user = user
            return True
        return False

    def all_users(self):
        return list(self.usuarios.keys())

    def get_user(self, username):
        return self.usuarios.get(username)

    def add_user(self, nombre):
        if nombre in self.usuarios:
            return False, "El usuario ya existe."
        self.usuarios[nombre] = {"nombre": nombre, "es_admin": False}
        write_json(USERS_PATH, self.usuarios)
        return True, f"Usuario '{nombre}' agregado correctamente."

    def is_admin(self, usuario):
        if not usuario:
            return False
        return usuario.get("es_admin", False)

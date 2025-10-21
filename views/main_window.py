# views/main_window.py
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QListWidget,
    QLabel, QTextEdit, QInputDialog, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QDialog
from datetime import datetime

from views.login_dialog import LoginDialog
from core.user_manager import UserManager
from core.fat_manager import (
    crear_archivo, listar_archivos, listar_papelera, leer_archivo,
    modificar_archivo, eliminar_archivo, recuperar_archivo, obtener_fat,
    vaciar_papelera
)
from core.permission_manager import verificar_permiso, asignar_permiso, revocar_permiso
from core.file_utils import write_json, fat_dir


class MainWindow(QMainWindow):
    def __init__(self, usuario_actual, user_manager):
        super().__init__()
        self.usuario_actual = usuario_actual
        self.user_manager = user_manager
        self.modo_papelera = False
        self.setWindowTitle(f"Simulador FAT - Usuario: {self.usuario_actual.get('nombre')}")
        self.resize(950, 600)
        self.setup_ui()
        self.refresh_file_list()

    def setup_ui(self):
        central = QWidget()
        main_layout = QHBoxLayout()
        left = QVBoxLayout()
        right = QVBoxLayout()

        self.btn_logout = QPushButton("Cerrar sesión")
        self.btn_logout.clicked.connect(self.cerrar_sesion)
        left.addWidget(self.btn_logout)

        self.btn_add_user = QPushButton("Agregar usuario")
        self.btn_add_user.clicked.connect(self.agregar_usuario)
        left.addWidget(self.btn_add_user)

        self.btn_crear = QPushButton("Crear archivo")
        self.btn_crear.clicked.connect(self.crear_archivo_dialog)
        left.addWidget(self.btn_crear)

        self.btn_ver_papelera = QPushButton("Ver papelera")
        self.btn_ver_papelera.clicked.connect(self.ver_papelera)
        left.addWidget(self.btn_ver_papelera)

        self.btn_refrescar = QPushButton("Refrescar lista")
        self.btn_refrescar.clicked.connect(self.refresh_file_list)
        left.addWidget(self.btn_refrescar)

        self.btn_vaciar_papelera = QPushButton("Vaciar papelera")
        self.btn_vaciar_papelera.clicked.connect(self.vaciar_papelera_accion)
        left.addWidget(self.btn_vaciar_papelera)

        left.addWidget(QLabel("Archivos disponibles:"))
        self.list_files = QListWidget()
        self.list_files.itemClicked.connect(self.on_select_file)
        left.addWidget(self.list_files)

        self.lbl_meta = QLabel("Selecciona un archivo para ver detalles")
        self.lbl_meta.setStyleSheet("color: #dcdcdc;")
        right.addWidget(self.lbl_meta)

        self.text_preview = QTextEdit()
        self.text_preview.setReadOnly(True)
        right.addWidget(self.text_preview, 1)

        actions_layout = QHBoxLayout()
        self.btn_abrir = QPushButton("Abrir")
        self.btn_modificar = QPushButton("Modificar")
        self.btn_eliminar = QPushButton("Eliminar")
        self.btn_recuperar = QPushButton("Recuperar")
        self.btn_permisos = QPushButton("Gestionar permisos")

        self.btn_abrir.clicked.connect(self.abrir_archivo)
        self.btn_modificar.clicked.connect(self.modificar_archivo_dialog)
        self.btn_eliminar.clicked.connect(self.eliminar_archivo)
        self.btn_recuperar.clicked.connect(self.recuperar_archivo)
        self.btn_permisos.clicked.connect(self.gestionar_permisos)

        for b in [self.btn_abrir, self.btn_modificar, self.btn_eliminar, self.btn_recuperar, self.btn_permisos]:
            actions_layout.addWidget(b)

        right.addLayout(actions_layout)
        main_layout.addLayout(left, 2)
        main_layout.addLayout(right, 5)

        self.setStyleSheet("""
            QMainWindow { background-color: #1e1e1e; color: white; }
            QLabel { color: #dcdcdc; }
            QListWidget { background-color: #2c2c2c; color: white; border-radius: 8px; padding: 6px; }
            QPushButton {
                padding: 6px; border-radius: 8px;
                background-color: #444; color: white;
            }
            QPushButton:hover { background-color: #666; }
            QTextEdit {
                background-color: #101010; color: #00ffcc;
                font-family: Consolas; font-size: 13px;
                border-radius: 6px;
            }
        """)

        central.setLayout(main_layout)
        self.setCentralWidget(central)
        self.actualizar_visibilidad_botones()

    def actualizar_visibilidad_botones(self):
        es_admin = self.user_manager.is_admin(self.usuario_actual)
        self.btn_add_user.setVisible(es_admin)
        self.btn_permisos.setVisible(es_admin)
        self.btn_recuperar.setVisible(self.modo_papelera)
        self.btn_vaciar_papelera.setVisible(es_admin and self.modo_papelera)

    def cerrar_sesion(self):
        self.hide()
        dlg = LoginDialog(self.user_manager)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.usuario_actual = self.user_manager.current_user
            self.setWindowTitle(f"Simulador FAT - Usuario: {self.usuario_actual.get('nombre')}")
            self.refresh_file_list()
            self.actualizar_visibilidad_botones()
            self.show()
        else:
            self.close()

    def agregar_usuario(self):
        nombre, ok = QInputDialog.getText(self, "Nuevo usuario", "Nombre de usuario:")
        if not ok or not nombre:
            return
        ok2, msg = self.user_manager.add_user(nombre)
        QMessageBox.information(self, "Resultado", msg)

    def refresh_file_list(self):
        self.list_files.clear()
        self.modo_papelera = False
        for fat in listar_archivos():
            display = f"{fat['nombre']}  | owner: {fat['owner']}  | tamaño: {fat['tamaño']} chars"
            self.list_files.addItem(display)
        self.lbl_meta.setText("Selecciona un archivo para ver detalles")
        self.text_preview.clear()
        self.actualizar_visibilidad_botones()

    def get_selected_nombre(self):
        item = self.list_files.currentItem()
        return item.text().split("  |")[0].strip() if item else None

    def on_select_file(self):
        nombre = self.get_selected_nombre()
        fat = obtener_fat(nombre)
        if not fat:
            self.lbl_meta.setText("Error leyendo metadatos")
            return

        def fmt_fecha(iso):
            if not iso: return "-"
            dt = datetime.fromisoformat(iso)
            return dt.strftime("%d/%m/%Y %H:%M")

        permisos = fat.get("permisos", {})
        lectura = ", ".join(permisos.get("lectura", [])) or "Ninguno"
        escritura = ", ".join(permisos.get("escritura", [])) or "Ninguno"

        meta = (
            f"<b>Nombre:</b> {fat['nombre']}<br>"
            f"<b>Owner:</b> {fat['owner']}<br>"
            f"<b>Tamaño:</b> {fat['tamaño']} caracteres<br>"
            f"<b>Creado:</b> {fmt_fecha(fat['fechas'].get('creacion'))}<br>"
            f"<b>Modificado:</b> {fmt_fecha(fat['fechas'].get('modificacion'))}<br>"
            f"<b>Permisos:</b><br>"
            f"Lectura: {lectura}<br>"
            f"Escritura: {escritura}"
        )
        self.lbl_meta.setText(meta)
        self.text_preview.clear()

    def crear_archivo_dialog(self):
        nombre, ok = QInputDialog.getText(self, "Crear archivo", "Nombre del archivo:")
        if not ok or not nombre:
            return
        if obtener_fat(nombre):
            QMessageBox.warning(self, "Error", "Ya existe un archivo con ese nombre.")
            return
        contenido, ok2 = QInputDialog.getMultiLineText(self, "Contenido", "Contenido del archivo:")
        if not ok2:
            return
        crear_archivo(nombre, contenido, self.usuario_actual.get("nombre"))
        QMessageBox.information(self, "Éxito", f"Archivo '{nombre}' creado correctamente.")
        self.refresh_file_list()

    def abrir_archivo(self):
        nombre = self.get_selected_nombre()
        fat = obtener_fat(nombre)
        if not fat:
            QMessageBox.warning(self, "Error", "No se pudo cargar el archivo.")
            return
        if not verificar_permiso(self.usuario_actual, "leer", fat):
            QMessageBox.warning(self, "Acceso denegado", "No tienes permiso de lectura.")
            return
        contenido = leer_archivo(nombre) or ""
        self.text_preview.setPlainText(contenido)

    def modificar_archivo_dialog(self):
        nombre = self.get_selected_nombre()
        fat = obtener_fat(nombre)
        if not fat:
            QMessageBox.warning(self, "Error", "No se pudo cargar el archivo.")
            return
        if not verificar_permiso(self.usuario_actual, "escribir", fat):
            QMessageBox.warning(self, "Acceso denegado", "No tienes permiso de escritura.")
            return
        contenido_actual = leer_archivo(nombre) or ""
        nuevo, ok = QInputDialog.getMultiLineText(self, "Modificar archivo", "Editar contenido:", contenido_actual)
        if not ok:
            return
        ok_flag, msg = modificar_archivo(nombre, nuevo, self.usuario_actual.get("nombre"))
        if ok_flag:
            QMessageBox.information(self, "Éxito", msg)
            self.refresh_file_list()
        else:
            QMessageBox.warning(self, "Error", msg)

    def eliminar_archivo(self):
        nombre = self.get_selected_nombre()
        fat = obtener_fat(nombre)
        if not fat:
            QMessageBox.warning(self, "Error", "No se pudo cargar el archivo.")
            return
        if not verificar_permiso(self.usuario_actual, "eliminar", fat):
            QMessageBox.warning(self, "Acceso denegado", "No tienes permiso para eliminar.")
            return
        confirm = QMessageBox.question(
            self, "Confirmar eliminación",
            f"¿Deseas mover '{nombre}' a la papelera?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return
        ok, msg = eliminar_archivo(nombre, self.usuario_actual.get("nombre"))
        if ok:
            QMessageBox.information(self, "Hecho", msg)
            self.refresh_file_list()
        else:
            QMessageBox.warning(self, "Error", msg)

    def ver_papelera(self):
        if not self.modo_papelera:
            self.list_files.clear()
            self.modo_papelera = True
            for fat in listar_papelera():
                display = f"{fat['nombre']}  | owner: {fat['owner']}  | tamaño: {fat['tamaño']}"
                self.list_files.addItem(display)
            self.lbl_meta.setText("Mostrando papelera")
            self.text_preview.clear()
        else:
            self.refresh_file_list()
        self.actualizar_visibilidad_botones()

    def vaciar_papelera_accion(self):
        if not self.user_manager.is_admin(self.usuario_actual):
            QMessageBox.warning(self, "Acceso denegado", "Solo el administrador puede vaciar la papelera.")
            return
        confirm = QMessageBox.question(
            self, "Confirmar",
            "¿Deseas eliminar permanentemente todos los archivos de la papelera?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return
        eliminados = vaciar_papelera()
        QMessageBox.information(self, "Hecho", f"Se eliminaron {eliminados} archivo(s).")
        self.ver_papelera()

    def recuperar_archivo(self):
        nombre = self.get_selected_nombre()
        if not nombre:
            QMessageBox.warning(self, "Aviso", "Selecciona un archivo de la papelera.")
            return

        fat = obtener_fat(nombre)
        if not fat:
            QMessageBox.warning(self, "Error", "No se pudo cargar el archivo.")
            return

        # Solo el admin o el owner pueden recuperar
        es_admin = self.user_manager.is_admin(self.usuario_actual)
        es_owner = fat.get("owner") == self.usuario_actual.get("nombre")
        if not (es_admin or es_owner):
            QMessageBox.warning(self, "Acceso denegado", "Solo el administrador o el propietario pueden recuperar el archivo.")
            return

        ok, msg = recuperar_archivo(nombre, self.usuario_actual.get("nombre"))
        if ok:
            QMessageBox.information(self, "Hecho", msg)
            self.ver_papelera()
        else:
            QMessageBox.warning(self, "Error", msg)


    def gestionar_permisos(self):
        if not self.user_manager.is_admin(self.usuario_actual):
            QMessageBox.warning(self, "Acceso denegado", "Solo el administrador puede gestionar permisos.")
            return

        nombre = self.get_selected_nombre()
        if not nombre:
            QMessageBox.warning(self, "Aviso", "Selecciona un archivo.")
            return
        fat = obtener_fat(nombre)
        if not fat:
            QMessageBox.warning(self, "Error", "No se pudo cargar el archivo.")
            return

        opt, ok = QInputDialog.getItem(
            self, "Permisos", "Acción:",
            ["Asignar lectura", "Asignar escritura", "Revocar lectura", "Revocar escritura"],
            0, False
        )
        if not ok:
            return

        permisos = fat.get("permisos", {})
        todos = [u for u in self.user_manager.all_users() if u != "admin"]
        if "Asignar" in opt:
            tipo = "lectura" if "lectura" in opt else "escritura"
            usuarios_disponibles = [u for u in todos if u not in permisos.get(tipo, [])]
            if not usuarios_disponibles:
                QMessageBox.information(self, "Aviso", "No hay usuarios disponibles para asignar.")
                return
            usuario_nombre, ok2 = QInputDialog.getItem(self, "Selecciona usuario", "Usuario:", usuarios_disponibles, 0, False)
            if not ok2:
                return
            ok3, msg = asignar_permiso(fat, tipo, usuario_nombre, self.usuario_actual)
        else:
            tipo = "lectura" if "lectura" in opt else "escritura"
            usuarios_con_permiso = permisos.get(tipo, [])
            if not usuarios_con_permiso:
                QMessageBox.information(self, "Aviso", "No hay usuarios con ese permiso.")
                return
            usuario_nombre, ok2 = QInputDialog.getItem(self, "Selecciona usuario", "Usuario:", usuarios_con_permiso, 0, False)
            if not ok2:
                return
            ok3, msg = revocar_permiso(fat, tipo, usuario_nombre, self.usuario_actual)

        if ok3:
            write_json(fat_dir / fat["ruta"], fat)
            QMessageBox.information(self, "Éxito", msg)
            self.refresh_file_list()
        else:
            QMessageBox.warning(self, "Error", msg)

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QComboBox, QPushButton, QMessageBox, QFrame
)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt

class LoginDialog(QDialog):
    def __init__(self, user_manager):
        super().__init__()
        self.setWindowTitle("Inicio de Sesión - Simulador FAT")
        self.setFixedSize(400, 250)
        self.user_manager = user_manager
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)

        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #2b2b2b;
                border-radius: 15px;
            }
        """)
        inner_layout = QVBoxLayout(frame)

        title = QLabel("Simulador FAT")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #00d2ff; margin-bottom: 15px;")

        inner_layout.addWidget(title)

        lbl_user = QLabel("Selecciona usuario:")
        lbl_user.setStyleSheet("color: white; font-size: 14px;")
        inner_layout.addWidget(lbl_user)

        self.combo = QComboBox()
        self.combo.addItems(self.user_manager.all_users())
        self.combo.setStyleSheet("""
            QComboBox {
                padding: 6px;
                font-size: 14px;
                border-radius: 8px;
            }
        """)
        inner_layout.addWidget(self.combo)

        self.btn_login = QPushButton("Iniciar sesión")
        self.btn_login.setStyleSheet("""
            QPushButton {
                background-color: #00d2ff;
                color: black;
                font-weight: bold;
                border-radius: 10px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #00aaff;
            }
        """)
        self.btn_login.clicked.connect(self.login)
        inner_layout.addWidget(self.btn_login)

        main_layout.addStretch()
        main_layout.addWidget(frame)
        main_layout.addStretch()

    def login(self):
        username = self.combo.currentText()
        if self.user_manager.authenticate(username):
            self.accept()
        else:
            QMessageBox.warning(self, "Error", "Usuario no válido")

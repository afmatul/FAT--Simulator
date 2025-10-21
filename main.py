import sys
from PyQt6.QtWidgets import QApplication, QDialog
from core.user_manager import UserManager
from views.login_dialog import LoginDialog
from views.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    user_mgr = UserManager()

    login = LoginDialog(user_mgr)
    if login.exec() == QDialog.DialogCode.Accepted:
        usuario_actual = user_mgr.current_user
        window = MainWindow(usuario_actual, user_mgr)
        window.show()
        sys.exit(app.exec())


main()
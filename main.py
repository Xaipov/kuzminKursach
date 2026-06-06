import sys
from PyQt5.QtWidgets import QApplication
from database import init_db
from auth_view import AuthView

if __name__ == '__main__':
    init_db()
    app = QApplication(sys.argv)
    auth = AuthView()
    if auth.exec_() == AuthView.Accepted:
        # Успешный вход - запускаем главное окно
        from main_window import MainWindow
        main = MainWindow(auth.user)
        main.show()
        sys.exit(app.exec_())
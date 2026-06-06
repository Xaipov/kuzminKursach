from PyQt5.QtWidgets import QMainWindow, QTabWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget, QAction, QToolBar, QMessageBox, QHeaderView
from PyQt5.QtCore import Qt
from models import get_all_currencies, get_rate, get_balance
from operation_dialog import OperationDialog
from rate_dialog import RateDialog
from admin_dialog import AdminDialog
from report_view import ReportView
from utils import log_action
from currency_loader import load_rates_from_cbr
from datetime import date

class MainWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setWindowTitle("АС Учета обмена валют")
        self.resize(800, 600)
        self.init_ui()

    def init_ui(self):
        # Центральный виджет с таблицей курсов и остатков
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Валюта", "Курс покупки", "Курс продажи", "Остаток", "Последнее обновление"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)
        self.refresh_rates_table()

        # Панель инструментов
        toolbar = QToolBar("Операции")
        self.addToolBar(toolbar)

        # Кнопки для администратора
        if self.user['role'] == 'admin':
            act_rates = QAction("Курсы валют", self)
            act_rates.triggered.connect(self.open_rate_dialog)
            toolbar.addAction(act_rates)

            act_admin = QAction("Пользователи", self)
            act_admin.triggered.connect(self.open_admin_dialog)
            toolbar.addAction(act_admin)

            act_load_rates = QAction("Загрузить курсы", self)
            act_load_rates.triggered.connect(self.load_rates)
            toolbar.addAction(act_load_rates)

        # Общие операции
        act_sell = QAction("Продажа", self)
        act_sell.triggered.connect(lambda: self.open_operation('sell'))
        toolbar.addAction(act_sell)

        act_buy = QAction("Покупка", self)
        act_buy.triggered.connect(lambda: self.open_operation('buy'))
        toolbar.addAction(act_buy)

        act_conv = QAction("Конверсия", self)
        act_conv.triggered.connect(lambda: self.open_operation('conversion'))
        toolbar.addAction(act_conv)

        act_report = QAction("Отчёты", self)
        act_report.triggered.connect(self.open_report)
        toolbar.addAction(act_report)

        # Строка состояния
        self.statusBar().showMessage(f"Пользователь: {self.user['username']} ({self.user['role']})")

    def refresh_rates_table(self):
        currencies = get_all_currencies()          # все валюты, включая RUB
        self.table.setRowCount(len(currencies))
        today = date.today().isoformat()
        for i, (cid, code, name) in enumerate(currencies):
            self.table.setItem(i, 0, QTableWidgetItem(f"{code} ({name})"))
            # Для RUB курсы не отображаем
            if code == 'RUB':
                self.table.setItem(i, 1, QTableWidgetItem("—"))
                self.table.setItem(i, 2, QTableWidgetItem("—"))
                self.table.setItem(i, 4, QTableWidgetItem("—"))
            else:
                rate = get_rate(cid, today)
                if rate:
                    self.table.setItem(i, 1, QTableWidgetItem(str(rate[0])))
                    self.table.setItem(i, 2, QTableWidgetItem(str(rate[1])))
                    self.table.setItem(i, 4, QTableWidgetItem(today))
                else:
                    self.table.setItem(i, 1, QTableWidgetItem("—"))
                    self.table.setItem(i, 2, QTableWidgetItem("—"))
                    self.table.setItem(i, 4, QTableWidgetItem("—"))
            balance = get_balance(cid)
            self.table.setItem(i, 3, QTableWidgetItem(f"{balance:.2f}"))

    def open_rate_dialog(self):
        dlg = RateDialog(self)
        if dlg.exec_():
            self.refresh_rates_table()
            log_action(f"Пользователь {self.user['username']} обновил курсы валют")

    def open_admin_dialog(self):
        dlg = AdminDialog(self)
        dlg.exec_()

    def open_operation(self, op_type):
        dlg = OperationDialog(op_type, self.user['id'])
        if dlg.exec_():
            self.refresh_rates_table()
            log_action(f"Пользователь {self.user['username']} выполнил операцию {op_type}")

    def open_report(self):
        view = ReportView(self)
        view.exec_()

    def load_rates(self):
        load_rates_from_cbr()
        self.refresh_rates_table()
        log_action("Загружены курсы ЦБ")
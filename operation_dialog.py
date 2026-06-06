from PyQt5.QtWidgets import QDialog, QComboBox, QLineEdit, QFormLayout, QDialogButtonBox, QMessageBox, QLabel
from models import get_all_currencies, get_rate, get_balance, update_balance, add_operation
from datetime import date

class OperationDialog(QDialog):
    def __init__(self, op_type, user_id):
        super().__init__()
        self.op_type = op_type
        self.user_id = user_id
        self.setWindowTitle({
            'buy': 'Покупка валюты',
            'sell': 'Продажа валюты',
            'conversion': 'Конверсия валюты'
        }.get(op_type, op_type.capitalize()))
        layout = QFormLayout()

        if op_type == 'conversion':
            self.currency_from = QComboBox()
            self.currency_to = QComboBox()
            currencies = get_all_currencies()          # все валюты, включая RUB
            for cid, code, name in currencies:
                self.currency_from.addItem(f"{code} — {name}", cid)
                self.currency_to.addItem(f"{code} — {name}", cid)
            layout.addRow("Из валюты:", self.currency_from)
            layout.addRow("В валюту:", self.currency_to)
        else:
            # Для покупки/продажи RUB не нужен в списке
            currencies = get_all_currencies(exclude_rub=True)
            self.currency_from = QComboBox()
            for cid, code, name in currencies:
                self.currency_from.addItem(f"{code} — {name}", cid)
            layout.addRow("Валюта:", self.currency_from)

        self.amount_edit = QLineEdit()
        layout.addRow("Сумма:", self.amount_edit)
        self.result_label = QLabel("")
        layout.addRow("Результат:", self.result_label)

        self.calc_btn = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.calc_btn.button(QDialogButtonBox.Ok).setText("Рассчитать")
        self.calc_btn.accepted.connect(self.calculate)
        self.calc_btn.rejected.connect(self.reject)
        layout.addRow(self.calc_btn)
        self.setLayout(layout)
        self.calculated = False

    def calculate(self):
        try:
            amount = float(self.amount_edit.text())
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Введите число")
            return

        today = date.today().isoformat()
        if self.op_type == 'buy':
            cid = self.currency_from.currentData()
            rate = get_rate(cid, today)
            if not rate:
                QMessageBox.warning(self, "Ошибка", "Курс покупки не установлен")
                return
            # Клиент продаёт amount валюты, мы платим рубли по курсу покупки
            result = amount * rate[0]
            self.result_label.setText(f"{result:.2f} RUB")
            self.amount_result = result
            self.rate_value = rate[0]
            self.calculated = True
            self.calc_btn.button(QDialogButtonBox.Ok).setText("Провести")
            self.calc_btn.accepted.disconnect()
            self.calc_btn.accepted.connect(self.execute)
        elif self.op_type == 'sell':
            cid = self.currency_from.currentData()
            rate = get_rate(cid, today)
            if not rate:
                QMessageBox.warning(self, "Ошибка", "Курс продажи не установлен")
                return
            # Клиент хочет купить amount валюты, платит рубли по курсу продажи
            result = amount * rate[1]
            self.result_label.setText(f"{result:.2f} RUB")
            self.amount_result = result
            self.rate_value = rate[1]
            self.calculated = True
            self.calc_btn.button(QDialogButtonBox.Ok).setText("Провести")
            self.calc_btn.accepted.disconnect()
            self.calc_btn.accepted.connect(self.execute)
        else:  # conversion
            cid_from = self.currency_from.currentData()
            cid_to = self.currency_to.currentData()
            if cid_from == cid_to:
                QMessageBox.warning(self, "Ошибка", "Выберите разные валюты")
                return
            rate_from = get_rate(cid_from, today)
            rate_to = get_rate(cid_to, today)
            if not rate_from or not rate_to:
                QMessageBox.warning(self, "Ошибка", "Курсы не установлены")
                return
            rub_amount = amount * rate_from[0]
            result = rub_amount / rate_to[1]
            self.result_label.setText(f"{result:.2f} {self.currency_to.currentText().split('—')[0].strip()}")
            self.rate_value = f"{rate_from[0]}/{rate_to[1]}"
            self.amount_result = result
            self.calculated = True
            self.calc_btn.button(QDialogButtonBox.Ok).setText("Провести")
            self.calc_btn.accepted.disconnect()
            self.calc_btn.accepted.connect(self.execute)

    def execute(self):
        amount = float(self.amount_edit.text())
        if self.op_type == 'buy':
            cid = self.currency_from.currentData()
            # Остаток рублей не проверяем (учебный режим)
            update_balance(cid, amount)               # приход валюты
            update_balance(1, -self.amount_result)    # расход рублей
            add_operation('buy', 1, cid, amount, self.amount_result, self.rate_value, self.user_id)
        elif self.op_type == 'sell':
            cid = self.currency_from.currentData()
            balance = get_balance(cid)
            if amount > balance:
                QMessageBox.warning(self, "Ошибка", "Недостаточно валюты в кассе")
                return
            update_balance(cid, -amount)              # расход валюты
            update_balance(1, self.amount_result)     # приход рублей
            add_operation('sell', cid, 1, amount, self.amount_result, self.rate_value, self.user_id)
        elif self.op_type == 'conversion':
            cid_from = self.currency_from.currentData()
            cid_to = self.currency_to.currentData()
            balance = get_balance(cid_from)
            if amount > balance:
                QMessageBox.warning(self, "Ошибка", "Недостаточно исходной валюты")
                return
            update_balance(cid_from, -amount)
            update_balance(cid_to, self.amount_result)
            add_operation('conversion', cid_from, cid_to, amount, self.amount_result, self.rate_value, self.user_id)
        self.accept()
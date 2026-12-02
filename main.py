import os
import sys
import sqlite3
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QDialog,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
)
from main_ui import Ui_MainWindow
from add_edit_coffee_ui import Ui_AddEditCoffeeForm


def get_db_path():
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, 'data', 'coffee.sqlite')


DB_PATH = get_db_path()


class AddEditCoffeeForm(QDialog, Ui_AddEditCoffeeForm):
    def __init__(self, coffee_id=None):
        super().__init__()
        self.setupUi(self)
        self.coffee_id = coffee_id
        self.saveButton.clicked.connect(self.save_data)

        if self.coffee_id is not None:
            self.setWindowTitle('Редактирование записи о кофе')
            self.load_coffee_data()
        else:
            self.setWindowTitle('Добавление записи о кофе')

    def load_coffee_data(self):
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        row = cur.execute(
            "SELECT sort_name, roast_degree, ground_or_beans, taste_description, price, package_volume "
            "FROM coffee WHERE id = ?",
            (self.coffee_id,),
        ).fetchone()
        conn.close()

        if row:
            self.sortNameEdit.setText(row[0])
            self.roastCombo.setCurrentText(row[1])
            self.groundOrBeansCombo.setCurrentText(row[2])
            self.tasteEdit.setPlainText(row[3] or '')
            self.priceSpin.setValue(float(row[4]))
            self.volumeSpin.setValue(int(row[5]))

    def save_data(self):
        sort_name = self.sortNameEdit.text().strip()
        if not sort_name:
            QMessageBox.warning(self, 'Ошибка', 'Введите название сорта кофе!')
            return

        roast_degree = self.roastCombo.currentText()
        ground_or_beans = self.groundOrBeansCombo.currentText()
        taste_description = self.tasteEdit.toPlainText().strip()
        price = self.priceSpin.value()
        package_volume = self.volumeSpin.value()

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()

        if self.coffee_id is None:
            cur.execute(
                '''
                INSERT INTO coffee (sort_name, roast_degree, ground_or_beans, taste_description, price, package_volume)
                VALUES (?, ?, ?, ?, ?, ?)
                ''',
                (sort_name, roast_degree, ground_or_beans, taste_description, price, package_volume),
            )
        else:
            cur.execute(
                '''
                UPDATE coffee
                SET sort_name = ?, roast_degree = ?, ground_or_beans = ?,
                    taste_description = ?, price = ?, package_volume = ?
                WHERE id = ?
                ''',
                (sort_name, roast_degree, ground_or_beans, taste_description, price, package_volume, self.coffee_id),
            )

        conn.commit()
        conn.close()
        self.accept()


class CoffeeApp(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setup_table()
        self.addButton.clicked.connect(self.add_coffee)
        self.editButton.clicked.connect(self.edit_coffee)
        self.load_data()

    def setup_table(self):
        self.tableWidget.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tableWidget.verticalHeader().setVisible(False)

    def load_data(self):
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        result = cur.execute("SELECT * FROM coffee").fetchall()
        conn.close()

        headers = [
            'ID',
            'Название сорта',
            'Степень обжарки',
            'Молотый/в зернах',
            'Описание вкуса',
            'Цена',
            'Объем упаковки',
        ]

        self.tableWidget.setColumnCount(len(headers))
        self.tableWidget.setHorizontalHeaderLabels(headers)
        self.tableWidget.setRowCount(len(result))

        for row_idx, row_data in enumerate(result):
            for col_idx, value in enumerate(row_data):
                self.tableWidget.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

        header = self.tableWidget.horizontalHeader()
        for col in range(len(headers)):
            if col == 4:
                header.setSectionResizeMode(col, QHeaderView.ResizeMode.Stretch)
            else:
                header.setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)

        self.tableWidget.resizeRowsToContents()

    def add_coffee(self):
        dialog = AddEditCoffeeForm()
        if dialog.exec():
            self.load_data()

    def edit_coffee(self):
        selected_rows = self.tableWidget.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.information(self, 'Внимание', 'Выберите строку для редактирования!')
            return

        row_idx = selected_rows[0].row()
        coffee_id = int(self.tableWidget.item(row_idx, 0).text())

        dialog = AddEditCoffeeForm(coffee_id)
        if dialog.exec():
            self.load_data()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.tableWidget.resizeRowsToContents()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = CoffeeApp()
    ex.show()
    sys.exit(app.exec())

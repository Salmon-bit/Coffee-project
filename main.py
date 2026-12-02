import sys
import sqlite3
from PyQt6 import uic
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
)


class CoffeeApp(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('main.ui', self)
        self.setup_table()
        self.load_data()

    def setup_table(self):
        self.tableWidget.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tableWidget.verticalHeader().setVisible(False)

    def load_data(self):
        conn = sqlite3.connect('coffee.sqlite')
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

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.tableWidget.resizeRowsToContents()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = CoffeeApp()
    ex.show()
    sys.exit(app.exec())

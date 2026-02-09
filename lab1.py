from PySide6 import QtWidgets
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox, QDialog
import sys
import psycopg2

class Data():
    def __init__(self):
        conn = psycopg2.connect(
            host='localhost',
            database='postgres',
            user='postgres',
            password='22222',
            port='5432'
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        cursor.execute("SELECT 1 FROM pg_database WHERE datname='lab1'")
        exists = cursor.fetchone()
        
        if not exists:
            cursor.execute("CREATE DATABASE lab1")
        
        cursor.close()
        conn.close()

        self.conn = psycopg2.connect(
            host = 'localhost',
            database = 'lab1',
            user = 'postgres',
            password = '22222',
            port = '5432'
        )
        self.cursor = self.conn.cursor()

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS Users (
                id SERIAL PRIMARY KEY,
                login VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(100) NOT NULL
            )
        ''')
        self.conn.commit()
    def avtor(self, login, password):
        self.cursor.execute(
            'SELECT login, password FROM Users WHERE login=%s and password=%s', (login, password)
        )
        user = self.cursor.fetchone()
        return user
    def registr(self, login, password):
        self.cursor.execute(
            'INSERT INTO Users (login, password) VALUES (%s, %s)', (login, password)
        )
        self.conn.commit()

class Avtorization(QMainWindow):
    def __init__(self, db = None):
        super().__init__()
        self.db = db if db else Data()

        self.setFixedSize(500, 350)
        self.move(200, 200)
        self.setWindowTitle("Авторизация")

        self.label = QtWidgets.QLabel(self)
        self.label.setText("Авторизация")
        self.label.setGeometry(210, 40, 80, 30)

        self.login = QtWidgets.QLineEdit(self)
        self.login.setGeometry(165, 120, 170, 30)
        self.login.setPlaceholderText("Введите логин")

        self.password = QtWidgets.QLineEdit(self)
        self.password.setGeometry(165, 160, 170, 30)
        self.password.setPlaceholderText("Введите пароль")
        self.password.setEchoMode(QtWidgets.QLineEdit.Password)

        self.button = QtWidgets.QPushButton(self)
        self.button.setText("Войти")
        self.button.setGeometry(115, 230, 120, 30)
        self.button.clicked.connect(self.click_button)

        self.button2 = QtWidgets.QPushButton(self)
        self.button2.setText("У меня нет аккаунта")
        self.button2.setGeometry(265, 230, 150, 30)
        self.button2.clicked.connect(self.click_button2)
    def click_button(self):
        login = self.login.text()
        password = self.password.text()
        user = self.db.avtor(login, password)
        if user:
            QMessageBox.information(self, "Успешно", "Вы успешно авторизовались")
        else:
            self.db.conn.rollback()
            QMessageBox.critical(self, "Ошибка", "Вы ввели неверный логин или пароль. Пожалуйста проверьте ещё раз введенные данные")
    def click_button2(self):
        Registration(self.db).exec()

class Registration(QDialog):
    def __init__(self, db):
        super().__init__()
        self.db = db

        self.setFixedSize(500, 350)
        self.move(300, 200)
        self.setWindowTitle("Регистрация")

        self.label = QtWidgets.QLabel(self)
        self.label.setText("Регистрация")
        self.label.setGeometry(210, 40, 80, 30)

        self.login = QtWidgets.QLineEdit(self)
        self.login.setGeometry(165, 120, 170, 30)
        self.login.setPlaceholderText("Введите логин")

        self.password = QtWidgets.QLineEdit(self)
        self.password.setGeometry(165, 160, 170, 30)
        self.password.setPlaceholderText("Введите пароль")
        self.password.setEchoMode(QtWidgets.QLineEdit.Password)

        self.button = QtWidgets.QPushButton(self)
        self.button.setText("Зарегистрироваться")
        self.button.setGeometry(165, 230, 170, 30)
        self.button.clicked.connect(self.click_button)
    def click_button(self):
        login = self.login.text()
        password = self.password.text()
        if not login or not password:
            QMessageBox.critical(self, "Ошибка", "Заполните все поля")
            return
        if len(password)<8:
            QMessageBox.critical(self, "Ошибка", "Пароль должен быть не менее 8 символов")
            return
        if not password.isascii() or not password.isalnum():
            QMessageBox.critical(self, "Ошибка", "Пароль должен содержать только английские буквы и цифры")
            return
        try:
            self.db.registr(login, password)
            QMessageBox.information(self, "Успешно", "Вы успешно зарегистрировались")
            self.hide()
        except psycopg2.errors.UniqueViolation:
            self.db.conn.rollback()
            QMessageBox.critical(self, "Ошибка", "Такой пользователь уже зарегистрирован")


    
if __name__ == "__main__":
    app = QApplication(sys.argv)
    db = Data()
    window = Avtorization(db)
    window.show()
    sys.exit(app.exec())
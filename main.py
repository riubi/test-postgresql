# Попина Руслан, Вариант 20
# Задание: Таблицы водители и машины без связей с другими таблицами.
# Реализовать CRUD для водителей, просмотр/добавление/удаление/редактирование машин по водителю.

import sys
import re
from datetime import datetime
sys.path.append('tables')

from project_config import *
from dbconnection import *
from drivers_table import *
from cars_table import *

class Main:
    config = ProjectConfig()
    connection = DbConnection(config)

    def __init__(self):
        DbTable.dbconn = self.connection
        self.driver_id = -1
        self.driver_obj = None

    def db_init(self):
        dt = DriversTable()
        ct = CarsTable()
        dt.create()
        ct.create()

    def db_insert_sample(self):
        dt = DriversTable()
        ct = CarsTable()
        dt.insert_safe(["Иванов", "Петр", "Сергеевич", "1985-03-15", "771234567890", "4510", "123456"])
        dt.insert_safe(["Сидоров", "Алексей", "Иванович", "1990-07-22", "772345678901", "4515", "234567"])
        dt.insert_safe(["Козлов", "Дмитрий", "Андреевич", "1988-11-08", "501234567890", "5012", "345678"])
        ct.insert_safe(["Toyota Camry", "business", "A001AA77", "black", 2022, 1])
        ct.insert_safe(["Hyundai Solaris", "economy", "B123BC50", "white", 2020, 1])
        ct.insert_safe(["Kia Rio", "economy", "E789EE99", "yellow", 2021, 2])

    def db_drop(self):
        ct = CarsTable()
        dt = DriversTable()
        ct.drop()
        dt.drop()

    def show_main_menu(self):
        menu = """
========================================
Таксопарк - Главное меню
========================================
1 - Просмотр водителей
2 - Сброс и инициализация таблиц
9 - Выход"""
        print(menu)

    def read_input(self, prompt="=> "):
        return input(prompt).strip()

    def validate_date(self, date_str):
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def validate_inn(self, inn):
        return bool(re.match(r'^\d{12}$', inn))

    def validate_passport_series(self, series):
        return bool(re.match(r'^\d{4}$', series))

    def validate_passport_number(self, number):
        return bool(re.match(r'^\d{6}$', number))

    def validate_year(self, year_str):
        try:
            year = int(year_str)
            return 1990 <= year <= datetime.now().year
        except ValueError:
            return False

    def validate_car_class(self, car_class):
        return car_class in ('business', 'economy')

    # === ВОДИТЕЛИ ===

    def show_drivers(self):
        self.driver_id = -1
        self.driver_obj = None
        print("\n--- Список водителей ---")
        print("№\tФамилия\t\tИмя\t\tОтчество")
        print("-" * 60)
        lst = DriversTable().all()
        for idx, row in enumerate(lst, 1):
            patronymic = row['patronymic'] if row['patronymic'] else "-"
            print(f"{idx}\t{row['last_name']}\t\t{row['first_name']}\t\t{patronymic}")
        print("-" * 60)
        menu = """
Операции:
0 - Главное меню
3 - Добавить водителя
4 - Удалить водителя
5 - Редактировать водителя
6 - Машины водителя
9 - Выход"""
        print(menu)

    def after_show_drivers(self, choice):
        if choice == "3":
            self.add_driver()
            return "1"
        elif choice == "4":
            self.delete_driver()
            return "1"
        elif choice == "5":
            self.edit_driver()
            return "1"
        elif choice == "6":
            return self.show_cars_by_driver()
        elif choice in ("0", "9"):
            return choice
        else:
            print("Неверный выбор!")
            return "1"

    def add_driver(self):
        print("\n--- Добавление водителя ---")
        
        last_name = self.read_input("Фамилия (0 - отмена): ")
        if last_name == "0" or not last_name:
            return
        if len(last_name) > 50:
            print("Ошибка: фамилия слишком длинная (макс. 50 символов)")
            return

        first_name = self.read_input("Имя (0 - отмена): ")
        if first_name == "0" or not first_name:
            return
        if len(first_name) > 50:
            print("Ошибка: имя слишком длинное (макс. 50 символов)")
            return

        patronymic = self.read_input("Отчество (Enter - пропустить, 0 - отмена): ")
        if patronymic == "0":
            return
        if len(patronymic) > 50:
            print("Ошибка: отчество слишком длинное (макс. 50 символов)")
            return
        patronymic = patronymic if patronymic else None

        birth_date = self.read_input("Дата рождения (ГГГГ-ММ-ДД, 0 - отмена): ")
        if birth_date == "0":
            return
        if not self.validate_date(birth_date):
            print("Ошибка: неверный формат даты")
            return

        inn = self.read_input("ИНН (12 цифр, 0 - отмена): ")
        if inn == "0":
            return
        if not self.validate_inn(inn):
            print("Ошибка: ИНН должен содержать 12 цифр")
            return

        passport_series = self.read_input("Серия паспорта (4 цифры, 0 - отмена): ")
        if passport_series == "0":
            return
        if not self.validate_passport_series(passport_series):
            print("Ошибка: серия должна содержать 4 цифры")
            return

        passport_number = self.read_input("Номер паспорта (6 цифр, 0 - отмена): ")
        if passport_number == "0":
            return
        if not self.validate_passport_number(passport_number):
            print("Ошибка: номер должен содержать 6 цифр")
            return

        try:
            DriversTable().insert_safe([last_name, first_name, patronymic, birth_date, inn, passport_series, passport_number])
            print("Водитель добавлен!")
        except Exception as e:
            print(f"Ошибка при добавлении: {e}")
            self.connection.conn.rollback()

    def delete_driver(self):
        print("\n--- Удаление водителя ---")
        num = self.read_input("Номер строки водителя (0 - отмена): ")
        if num == "0":
            return
        try:
            num = int(num)
        except ValueError:
            print("Ошибка: введите число")
            return

        driver = DriversTable().find_by_position(num)
        if not driver:
            print("Водитель не найден!")
            return

        print(f"Удалить: {driver['last_name']} {driver['first_name']} {driver['patronymic'] or ''}?")
        confirm = self.read_input("1 - Да, 0 - Нет: ")
        if confirm == "1":
            try:
                DriversTable().delete_by_id(driver['driver_id'])
                print("Водитель удален!")
            except Exception as e:
                print(f"Ошибка при удалении: {e}")
                self.connection.conn.rollback()

    def edit_driver(self):
        print("\n--- Редактирование водителя ---")
        num = self.read_input("Номер строки водителя (0 - отмена): ")
        if num == "0":
            return
        try:
            num = int(num)
        except ValueError:
            print("Ошибка: введите число")
            return

        driver = DriversTable().find_by_position(num)
        if not driver:
            print("Водитель не найден!")
            return

        print(f"Редактирование: {driver['last_name']} {driver['first_name']}")
        print("(Enter - оставить текущее значение, 0 - отмена)")

        last_name = self.read_input(f"Фамилия [{driver['last_name']}]: ") or driver['last_name']
        if last_name == "0":
            return
        first_name = self.read_input(f"Имя [{driver['first_name']}]: ") or driver['first_name']
        if first_name == "0":
            return
        patronymic = self.read_input(f"Отчество [{driver['patronymic'] or '-'}]: ")
        if patronymic == "0":
            return
        patronymic = patronymic if patronymic else driver['patronymic']

        current_date = str(driver['birth_date'])
        birth_date = self.read_input(f"Дата рождения [{current_date}]: ") or current_date
        if birth_date == "0":
            return
        if not self.validate_date(birth_date):
            print("Ошибка: неверный формат даты")
            return

        inn = self.read_input(f"ИНН [{driver['inn']}]: ") or driver['inn']
        if inn == "0":
            return
        if not self.validate_inn(inn):
            print("Ошибка: ИНН должен содержать 12 цифр")
            return

        passport_series = self.read_input(f"Серия паспорта [{driver['passport_series']}]: ") or driver['passport_series']
        if passport_series == "0":
            return
        passport_number = self.read_input(f"Номер паспорта [{driver['passport_number']}]: ") or driver['passport_number']
        if passport_number == "0":
            return

        try:
            DriversTable().update_by_id(driver['driver_id'], [last_name, first_name, patronymic, birth_date, inn, passport_series, passport_number])
            print("Данные обновлены!")
        except Exception as e:
            print(f"Ошибка при обновлении: {e}")
            self.connection.conn.rollback()

    # === МАШИНЫ ===

    def show_cars_by_driver(self):
        print("\n--- Выбор водителя ---")
        num = self.read_input("Номер строки водителя (0 - отмена): ")
        if num == "0":
            return "1"
        try:
            num = int(num)
        except ValueError:
            print("Ошибка: введите число")
            return "1"

        driver = DriversTable().find_by_position(num)
        if not driver:
            print("Водитель не найден!")
            return "1"

        self.driver_id = driver['driver_id']
        self.driver_obj = driver
        return self.show_cars_list()

    def show_cars_list(self):
        print(f"\n--- Машины водителя: {self.driver_obj['last_name']} {self.driver_obj['first_name']} ---")
        print("№\tМарка\t\tКласс\t\tНомер\t\tЦвет\tГод")
        print("-" * 70)
        lst = CarsTable().all_by_driver_id(self.driver_id)
        for idx, row in enumerate(lst, 1):
            print(f"{idx}\t{row['brand']}\t{row['car_class']}\t\t{row['license_plate']}\t{row['color']}\t{row['manufacture_year']}")
        print("-" * 70)
        menu = """
Операции:
0 - Главное меню
1 - К списку водителей
3 - Добавить машину
4 - Удалить машину
7 - Редактировать машину
9 - Выход"""
        print(menu)
        choice = self.read_input()
        return self.after_show_cars(choice)

    def after_show_cars(self, choice):
        if choice == "3":
            self.add_car()
            return self.show_cars_list()
        elif choice == "4":
            self.delete_car()
            return self.show_cars_list()
        elif choice == "7":
            self.edit_car()
            return self.show_cars_list()
        elif choice == "1":
            return "1"
        elif choice == "0":
            return "0"
        elif choice == "9":
            return "9"
        else:
            print("Неверный выбор!")
            return self.show_cars_list()

    def add_car(self):
        print("\n--- Добавление машины ---")
        
        brand = self.read_input("Марка (0 - отмена): ")
        if brand == "0" or not brand:
            return
        if len(brand) > 50:
            print("Ошибка: марка слишком длинная")
            return

        car_class = self.read_input("Класс (business/economy, 0 - отмена): ")
        if car_class == "0":
            return
        if not self.validate_car_class(car_class):
            print("Ошибка: класс должен быть business или economy")
            return

        license_plate = self.read_input("Госномер (0 - отмена): ")
        if license_plate == "0" or not license_plate:
            return
        if len(license_plate) > 15:
            print("Ошибка: номер слишком длинный")
            return

        color = self.read_input("Цвет (0 - отмена): ")
        if color == "0" or not color:
            return

        year = self.read_input("Год выпуска (0 - отмена): ")
        if year == "0":
            return
        if not self.validate_year(year):
            print("Ошибка: неверный год (1990 - текущий)")
            return

        try:
            CarsTable().insert_safe([brand, car_class, license_plate, color, int(year), self.driver_id])
            print("Машина добавлена!")
        except Exception as e:
            print(f"Ошибка при добавлении: {e}")
            self.connection.conn.rollback()

    def delete_car(self):
        print("\n--- Удаление машины ---")
        num = self.read_input("Номер строки машины (0 - отмена): ")
        if num == "0":
            return
        try:
            num = int(num)
        except ValueError:
            print("Ошибка: введите число")
            return

        car = CarsTable().find_by_position_for_driver(num, self.driver_id)
        if not car:
            print("Машина не найдена!")
            return

        print(f"Удалить: {car['brand']} {car['license_plate']}?")
        confirm = self.read_input("1 - Да, 0 - Нет: ")
        if confirm == "1":
            try:
                CarsTable().delete_by_id(car['car_id'])
                print("Машина удалена!")
            except Exception as e:
                print(f"Ошибка при удалении: {e}")
                self.connection.conn.rollback()

    def edit_car(self):
        print("\n--- Редактирование машины ---")
        num = self.read_input("Номер строки машины (0 - отмена): ")
        if num == "0":
            return
        try:
            num = int(num)
        except ValueError:
            print("Ошибка: введите число")
            return

        car = CarsTable().find_by_position_for_driver(num, self.driver_id)
        if not car:
            print("Машина не найдена!")
            return

        print(f"Редактирование: {car['brand']} {car['license_plate']}")
        print("(Enter - оставить текущее, 0 - отмена)")

        brand = self.read_input(f"Марка [{car['brand']}]: ") or car['brand']
        if brand == "0":
            return

        car_class = self.read_input(f"Класс [{car['car_class']}]: ") or car['car_class']
        if car_class == "0":
            return
        if not self.validate_car_class(car_class):
            print("Ошибка: класс должен быть business или economy")
            return

        license_plate = self.read_input(f"Госномер [{car['license_plate']}]: ") or car['license_plate']
        if license_plate == "0":
            return

        color = self.read_input(f"Цвет [{car['color']}]: ") or car['color']
        if color == "0":
            return

        year = self.read_input(f"Год [{car['manufacture_year']}]: ") or str(car['manufacture_year'])
        if year == "0":
            return
        if not self.validate_year(year):
            print("Ошибка: неверный год")
            return

        try:
            CarsTable().update_by_id(car['car_id'], [brand, car_class, license_plate, color, int(year), self.driver_id])
            print("Данные обновлены!")
        except Exception as e:
            print(f"Ошибка при обновлении: {e}")
            self.connection.conn.rollback()

    # === ГЛАВНЫЙ ЦИКЛ ===

    def main_cycle(self):
        current = "0"
        while current != "9":
            if current == "0":
                self.show_main_menu()
                choice = self.read_input()
                if choice == "1":
                    current = "1"
                elif choice == "2":
                    self.db_drop()
                    self.db_init()
                    self.db_insert_sample()
                    print("Таблицы пересозданы!")
                elif choice == "9":
                    current = "9"
                else:
                    print("Неверный выбор!")
            elif current == "1":
                self.show_drivers()
                choice = self.read_input()
                current = self.after_show_drivers(choice)
        print("До свидания!")

    def test(self):
        DbTable.dbconn.test()


if __name__ == "__main__":
    m = Main()
    m.main_cycle()


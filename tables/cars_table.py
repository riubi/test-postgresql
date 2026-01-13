# Таблица Автомобили

from dbtable import *

class CarsTable(DbTable):
    def table_name(self):
        return self.dbconn.prefix + "cars"

    def columns(self):
        return {
            "car_id": ["serial", "PRIMARY KEY"],
            "brand": ["varchar(50)", "NOT NULL"],
            "car_class": ["varchar(10)", "NOT NULL", "CHECK(car_class IN ('business', 'economy'))"],
            "license_plate": ["varchar(15)", "NOT NULL", "UNIQUE"],
            "color": ["varchar(30)", "NOT NULL"],
            "manufacture_year": ["integer", "NOT NULL"],
            "driver_id": ["integer", "REFERENCES drivers(driver_id) ON DELETE SET NULL"]
        }

    def primary_key(self):
        return ['car_id']

    def column_names_without_id(self):
        res = list(self.columns().keys())
        res.remove('car_id')
        return res

    def find_by_position(self, num):
        sql = "SELECT * FROM " + self.table_name()
        sql += " ORDER BY " + ", ".join(self.primary_key())
        sql += " LIMIT 1 OFFSET %s"
        cur = self.dict_cursor()
        cur.execute(sql, (num - 1,))
        return cur.fetchone()

    def all_by_driver_id(self, driver_id):
        sql = "SELECT * FROM " + self.table_name()
        sql += " WHERE driver_id = %s"
        sql += " ORDER BY " + ", ".join(self.primary_key())
        cur = self.dict_cursor()
        cur.execute(sql, (driver_id,))
        return cur.fetchall()

    def delete_by_id(self, car_id):
        sql = "DELETE FROM " + self.table_name() + " WHERE car_id = %s"
        cur = self.dbconn.conn.cursor()
        cur.execute(sql, (car_id,))
        self.dbconn.conn.commit()

    def insert_safe(self, data):
        sql = "INSERT INTO " + self.table_name()
        sql += "(brand, car_class, license_plate, color, manufacture_year, driver_id) "
        sql += "VALUES (%s, %s, %s, %s, %s, %s)"
        cur = self.dbconn.conn.cursor()
        cur.execute(sql, tuple(data))
        self.dbconn.conn.commit()

    def update_by_id(self, car_id, data):
        sql = "UPDATE " + self.table_name() + " SET "
        sql += "brand = %s, car_class = %s, license_plate = %s, "
        sql += "color = %s, manufacture_year = %s, driver_id = %s "
        sql += "WHERE car_id = %s"
        cur = self.dbconn.conn.cursor()
        cur.execute(sql, (*data, car_id))
        self.dbconn.conn.commit()

    def find_by_position_for_driver(self, num, driver_id):
        sql = "SELECT * FROM " + self.table_name()
        sql += " WHERE driver_id = %s"
        sql += " ORDER BY " + ", ".join(self.primary_key())
        sql += " LIMIT 1 OFFSET %s"
        cur = self.dict_cursor()
        cur.execute(sql, (driver_id, num - 1))
        return cur.fetchone()

    def count(self):
        sql = "SELECT COUNT(*) FROM " + self.table_name()
        cur = self.dbconn.conn.cursor()
        cur.execute(sql)
        return cur.fetchone()[0]

    def count_by_driver(self, driver_id):
        sql = "SELECT COUNT(*) FROM " + self.table_name() + " WHERE driver_id = %s"
        cur = self.dbconn.conn.cursor()
        cur.execute(sql, (driver_id,))
        return cur.fetchone()[0]

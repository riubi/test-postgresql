# Таблица Водители

from dbtable import *

class DriversTable(DbTable):
    def table_name(self):
        return self.dbconn.prefix + "drivers"

    def columns(self):
        return {
            "driver_id": ["serial", "PRIMARY KEY"],
            "last_name": ["varchar(50)", "NOT NULL"],
            "first_name": ["varchar(50)", "NOT NULL"],
            "patronymic": ["varchar(50)"],
            "birth_date": ["date", "NOT NULL"],
            "inn": ["char(12)", "NOT NULL", "UNIQUE"],
            "passport_series": ["char(4)", "NOT NULL"],
            "passport_number": ["char(6)", "NOT NULL"]
        }

    def primary_key(self):
        return ['driver_id']

    def table_constraints(self):
        return ["UNIQUE(passport_series, passport_number)"]

    def column_names_without_id(self):
        res = list(self.columns().keys())
        res.remove('driver_id')
        return res

    def find_by_position(self, num):
        sql = "SELECT * FROM " + self.table_name()
        sql += " ORDER BY " + ", ".join(self.primary_key())
        sql += " LIMIT 1 OFFSET %s"
        cur = self.dict_cursor()
        cur.execute(sql, (num - 1,))
        return cur.fetchone()

    def delete_by_id(self, driver_id):
        sql = "DELETE FROM " + self.table_name() + " WHERE driver_id = %s"
        cur = self.dbconn.conn.cursor()
        cur.execute(sql, (driver_id,))
        self.dbconn.conn.commit()

    def update_by_id(self, driver_id, data):
        sql = "UPDATE " + self.table_name() + " SET "
        sql += "last_name = %s, first_name = %s, patronymic = %s, "
        sql += "birth_date = %s, inn = %s, passport_series = %s, passport_number = %s "
        sql += "WHERE driver_id = %s"
        cur = self.dbconn.conn.cursor()
        cur.execute(sql, (*data, driver_id))
        self.dbconn.conn.commit()

    def insert_safe(self, data):
        sql = "INSERT INTO " + self.table_name()
        sql += "(last_name, first_name, patronymic, birth_date, inn, passport_series, passport_number) "
        sql += "VALUES (%s, %s, %s, %s, %s, %s, %s)"
        cur = self.dbconn.conn.cursor()
        cur.execute(sql, tuple(data))
        self.dbconn.conn.commit()

    def count(self):
        sql = "SELECT COUNT(*) FROM " + self.table_name()
        cur = self.dbconn.conn.cursor()
        cur.execute(sql)
        return cur.fetchone()[0]

# import sqlite3
# from pathlib import Path
#
# DB_PATH = Path("database/app.db")
#
#
# class SQLiteService:
#
#     def __init__(self):
#         DB_PATH.parent.mkdir(exist_ok=True)
#
#         self.conn = sqlite3.connect(
#             DB_PATH,
#             check_same_thread=False
#         )
#
#         self.create_table()
#
#     def create_table(self):
#
#         cursor = self.conn.cursor()
#
#         cursor.execute("""
#         CREATE TABLE IF NOT EXISTS data (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#
#             No TEXT,
#             FileName TEXT,
#             File_Date TEXT,
#             Date TEXT,
#             EQPID TEXT,
#             LOTID TEXT,
#             ZONE TEXT,
#             SLOT TEXT,
#             FULLSITE TEXT,
#             BIN TEXT,
#             SCRAP TEXT,
#             QTY TEXT,
#             BCODE TEXT,
#
#             Fail INTEGER,
#             Handler TEXT,
#             EQP TEXT,
#             Model TEXT
#         )
#         """)
#
#         self.conn.commit()
#
#     def clear_table(self):
#
#         self.conn.execute(
#             "DELETE FROM data"
#         )
#
#         self.conn.commit()
#
#     def insert_dataframe(self, df):
#
#         df.to_sql(
#             "data",
#             self.conn,
#             if_exists="append",
#             index=False,
#             chunksize=50000
#         )
#
#         self.create_indexes()
#
#     def create_indexes(self):
#
#         cursor = self.conn.cursor()
#
#         cursor.execute(
#             "CREATE INDEX IF NOT EXISTS idx_eqp ON data(EQP)"
#         )
#
#         cursor.execute(
#             "CREATE INDEX IF NOT EXISTS idx_model ON data(Model)"
#         )
#
#         cursor.execute(
#             "CREATE INDEX IF NOT EXISTS idx_handler ON data(Handler)"
#         )
#
#         cursor.execute(
#             "CREATE INDEX IF NOT EXISTS idx_date ON data(Date)"
#         )
#
#         self.conn.commit()
#
#     def get_all_data(self):
#
#         cursor = self.conn.cursor()
#
#         cursor.execute(
#             "SELECT * FROM data"
#         )
#
#         return cursor.fetchall()
#
#     def get_headers(self):
#
#         cursor = self.conn.cursor()
#
#         cursor.execute(
#             "PRAGMA table_info(data)"
#         )
#
#         return [
#             row[1]
#             for row in cursor.fetchall()
#         ]
import sqlite3
import sys
from pathlib import Path
import re



def get_app_dir():
    """
    Trả về thư mục gốc của ứng dụng.

    - Khi chạy bằng Python:
        ARTs_App/

    - Khi chạy bằng EXE:
        Thư mục chứa file exe
    """

    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent

    return Path(__file__).resolve().parent.parent


APP_DIR = get_app_dir()

DB_DIR = APP_DIR / "database"

DB_PATH = DB_DIR / "app.db"


class SQLiteService:

    def __init__(self):

        DB_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        self.conn = sqlite3.connect(
            DB_PATH,
            check_same_thread=False
        )

        self.create_table()

    def create_table(self):

        cursor = self.conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

           
           
            File_Date TEXT,
           
            EQPID TEXT,
            LOTID TEXT,
            ZONE TEXT,
            SLOT TEXT,
            FULLSITE TEXT,
            BIN TEXT,
            SCRAP TEXT,
            QTY TEXT,
            BCODE TEXT,

            Fail INTEGER,
            Handler TEXT,
            EQP TEXT,
            Model TEXT
        )
        """)

        self.conn.commit()

    def clear_table(self):
        cursor = self.conn.cursor()

        cursor.execute(
            "DROP TABLE IF EXISTS data"
        )

        self.conn.commit()

        self.create_table()

        self.create_indexes()

    def insert_dataframe(self, df):

        df.to_sql(
            "data",
            self.conn,
            if_exists="append",
            index=False,
            chunksize=50000
        )

        self.create_indexes()

    def create_indexes(self):

        cursor = self.conn.cursor()

        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_eqp ON data(EQP)"
        )

        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_model ON data(Model)"
        )

        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_handler ON data(Handler)"
        )

        self.conn.commit()

    def get_all_data(self):

        cursor = self.conn.cursor()

        cursor.execute(
            "SELECT * FROM data"
        )

        return cursor.fetchall()

    def get_headers(self):

        cursor = self.conn.cursor()

        cursor.execute(
            "PRAGMA table_info(data)"
        )

        return [
            row[1]
            for row in cursor.fetchall()
        ]

    def close(self):

        if self.conn:
            self.conn.close()
    ##### LOẠI BỎ DỮ LIỆU TRÙNG LẶP CHO BỘ LỌC
    def get_distinct_values(
            self,
            column_name
    ):

        cursor = self.conn.cursor()

        if column_name == "SLOT":

            query = f"""
            SELECT DISTINCT {column_name}
            FROM data
            WHERE {column_name} IS NOT NULL
              AND {column_name} != ''
            ORDER BY CAST({column_name} AS INTEGER)
            """

        else:

            query = f"""
            SELECT DISTINCT {column_name}
            FROM data
            WHERE {column_name} IS NOT NULL
              AND {column_name} != ''
            ORDER BY {column_name}
            """

        cursor.execute(query)

        return [
            str(row[0])
            for row in cursor.fetchall()
        ]

    ####LẤY SCRAP CODE CHO BỘ LỌC
    def get_scrap_codes(self):

        cursor = self.conn.cursor()

        cursor.execute("""
                       SELECT SCRAP
                       FROM data
                       WHERE SCRAP IS NOT NULL
                         AND SCRAP != ''
              AND SCRAP != '-'
                       """)

        scrap_codes = set()

        for row in cursor.fetchall():

            scrap_text = str(row[0]).strip()

            if (
                    not scrap_text
                    or scrap_text == "-"
            ):
                continue

            for item in scrap_text.split(","):

                item = item.strip()

                if not item:
                    continue

                code = item.split(":")[0].strip()

                if code == "0":
                    code = "0000"

                if (
                        code.isdigit()
                        and len(code) == 4
                ):
                    scrap_codes.add(code)

        return sorted(
            scrap_codes,
            key=int
        )
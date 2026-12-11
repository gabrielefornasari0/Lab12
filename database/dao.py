from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta


class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    @staticmethod
    def read_all_magazzini():
        conn = DBConnect.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            try:
                cursor.execute("SELECT *"
                               " FROM magazzino ORDER BY id")
                result = {}
                for row in cursor:
                    magazzino = Magazzino(**row)
                    result[magazzino.id] = magazzino
                return result
            finally:
                cursor.close()
        finally:
            conn.close()

    @staticmethod
    def read_all_rotte_filtrate(year: int):
        conn = DBConnect.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            try:
                cursor.execute("SELECT * "
                               " FROM rotta "
                               " WHERE anno<=%s"
                               " ORDER BY id", (year,))
                result = {}
                for row in cursor:
                    rotta = Rotta(**row)
                    result[rotta.id] = rotta
                return result
            finally:
                cursor.close()
        finally:
            conn.close()



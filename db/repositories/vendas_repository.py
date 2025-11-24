from db.connection import get_connection

class VendasRepository:
    def consultar_id_venda(self, id_externo):
        query = """
            SELECT Id FROM Vendas
            Where IdExterno = %s
            LIMIT 1
        """
        connection = get_connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (id_externo,))
                result = cursor.fetchone()
                return result["Id"] if result else None
        finally:
            connection.close()
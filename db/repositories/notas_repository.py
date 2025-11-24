from db.connection import get_connection

class NotasFiscaisRepository:
    def get_nota_fiscal_by_venda(self, id_venda):

        query = "SELECT * FROM NotasFiscais WHERE IdVenda = %s"
        connection = get_connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (id_venda,))
                return cursor.fetchone() 
        finally:
            connection.close()

    def get_ultimo_numero(self):

        query = """
            SELECT Numero FROM NotasFiscais
            ORDER BY Numero DESC
            LIMIT 1
        """
        connection = get_connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(query)
                result = cursor.fetchone()
                return result["Numero"] if result else None  # Retorna o último número ou None
        finally:
            connection.close()

    def insert_nota(self, id_venda, chave_acesso, data, numero, serie):
        query = """
            INSERT INTO NotasFiscais (IdVenda, ChaveAcesso, Data, Numero, Serie)
            VALUES (%s, %s, %s, %s, %s)
        """
        connection = get_connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (id_venda, chave_acesso, data, numero, serie ))
                connection.commit()
                return cursor.rowcount  # Retorna o número de linhas afetadas
        except Exception as e:
            print(e)
        finally:
            connection.close()
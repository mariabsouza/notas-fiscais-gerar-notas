from db.connection import get_connection

class ProdutosRepository:
    def get_descricao_by_codigo(self, codigo):

        query = "SELECT Nome FROM Produtos WHERE Id = %s"
        connection = get_connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (codigo,))
                result = cursor.fetchone()
                return result["Nome"] if result else None  # Retorna a descrição ou None
        finally:
            connection.close()

import pymysql
import os
from services.parameters_store import get_parameter

def get_connection():

    try:
        db_host = get_parameter("/db-host")
        db_user = get_parameter("/db-user")
        db_password = get_parameter("/db-password", with_decryption=True)
        db_name = "NotasFiscais"  
        db_port = int(get_parameter("/db-port"))  
        
        # Criando conexão com o banco de dados
        connection = pymysql.connect(
            host=db_host,
            user=db_user,
            password=db_password,
            database=db_name,
            port=db_port,  
            cursorclass=pymysql.cursors.DictCursor
        )
        return connection
    except Exception as e:
        print(f"Erro ao conectar ao banco de dados: {e}")
        raise

import json
import random
from db.repositories.vendas_repository import VendasRepository
from entities.mensagem_sqs import converter
from db.repositories.notas_repository import NotasFiscaisRepository
from services.notas_fiscais import gerar_nota_fiscal

def lambda_handler(event, context):
    try:
        if isinstance(event, str):
            event = json.loads(event)

        for record in event['Records']:
            message_body = json.loads(record['body'])
            
            mensagem = converter(message_body)

            print("mensagem recebida: ", mensagem)

            notas_repo = NotasFiscaisRepository()
            vendas_repo = VendasRepository()

            nota_fiscal = notas_repo.get_nota_fiscal_by_venda(mensagem.pagamento.codigo_interno)

            if nota_fiscal:
                return {
                    'statusCode': 200,
                    'body': json.dumps('Nota fiscal já gerada anteriormente!')
                }

            numero_nf = mensagem.pagamento.codigo_interno

            if mensagem.pagamento.codigo_interno is None:
                numero_nf = vendas_repo.consultar_id_venda(mensagem.pagamento.codigo_externo)
                print("numero_nf redefinido para: ", numero_nf)

            chave_acesso = gerar_nota_fiscal(False, mensagem, numero_nf)
            
            notas_repo.insert_nota(mensagem.pagamento.codigo_interno, chave_acesso, mensagem.pagamento.data, mensagem.pagamento.codigo_interno, '1') 

        return {
            'statusCode': 200,
            'body': json.dumps('Mensagem processada com sucesso!')
        }

    except Exception as e:
        raise Exception(f"Alguma coisa deu errado {e}")


# event = {
#     "Records": [
#         {
#             "body": json.dumps({
#                 "cliente": {
#                     "nome": "Dina Tereza Montanari Leme Camargo ",
#                     "email": "dina@kzlab.com.br",
#                     "documento": "21293762822",
#                     "telefone": "5511973596973"
#                 },
#                 "produto": {
#                     "codigo": "f38a3450-0277-11f0-ae75-3d5f35161483",
#                     "nome": "Sobremesas Inesquecíveis da Lu"
#                 },
#                 "pagamento": {
#                     "metodo_pagamento": "pix",
#                     "data": "2025-04-06 18:53",
#                     "valor_total": 9.9,
#                     "codigo_externo": "2d2e0260-1872-4ac7-95d8-b608de525928",
#                     "codigo_interno": 10477
#                 },
#                 "status": "approved"
#             })
#         }
#     ]
# }

# response = lambda_handler(event, None)
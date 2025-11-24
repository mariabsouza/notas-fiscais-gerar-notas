import requests
from entities.mensagem_sqs import Venda


def notificar_erro(mensagem_sqs: Venda, erro_nota):
    url = "https://evolution-evolution.himm33.easypanel.host/message/sendText/Lurdes 2"

    headers = {
        "apikey": "xkswg7gABrZXawOGQgI8FyOCnOpg6W6I",
        "Content-Type": "application/json"
    }

    payload = {
        "text": f"Oops, deu errinho na nota fiscal. Gera na mão? A nota foi essa:\n\n*CPF cliente*: {mensagem_sqs.cliente.documento}\n*Código da venda*: {mensagem_sqs.pagamento.codigo_externo}\n\n\n*Erro para mandar para a Bia linda*: {erro_nota}*",
        "number": "5511961864945" 
    }

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code == 201:
        print("Requisição ao whatsapp bem-sucedida!")
        print("Resposta:", response.json())
    else:
        print(f"Erro na requisição: {response.status_code}")
        print("Detalhes:", response.text)
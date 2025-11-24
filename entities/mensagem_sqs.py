from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Optional, Any

@dataclass
class Cliente:
    nome: str
    email: str
    documento: str
    telefone: Optional[str]

@dataclass
class Produto:
    codigo: str
    nome: str

@dataclass
class Pagamento:
    metodo_pagamento: str
    data: str
    valor_total: Decimal
    codigo_externo: str
    codigo_interno: int

@dataclass
class Venda:
    cliente: Cliente
    produto: Produto
    pagamento: Pagamento
    status: str

def converter(mensagem_dict):
    mensagem_dict = limpar_strings(mensagem_dict)

    pagamento_data = mensagem_dict["pagamento"]
    pagamento_data["valor_total"] = formatar_valor(pagamento_data["valor_total"])

    return Venda(
        cliente=Cliente(**mensagem_dict["cliente"]),
        produto=Produto(**mensagem_dict["produto"]),
        pagamento=Pagamento(**pagamento_data),
        status=mensagem_dict["status"]
    )

def formatar_valor(valor):
    return Decimal(valor).quantize(Decimal('0.00'), rounding=ROUND_HALF_UP)

def limpar_strings(dado: Any):
    if isinstance(dado, dict):
        return {k: limpar_strings(v) for k, v in dado.items()}
    elif isinstance(dado, list):
        return [limpar_strings(item) for item in dado]
    elif isinstance(dado, str):
        return dado.strip()
    else:
        return dado

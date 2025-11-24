import tempfile
from pynfe.processamento.comunicacao import ComunicacaoSefaz
from pynfe.entidades.cliente import Cliente
from pynfe.entidades.emitente import Emitente
from pynfe.entidades.notafiscal import NotaFiscal
from pynfe.entidades.fonte_dados import _fonte_dados
from pynfe.processamento.serializacao import SerializacaoXML
from pynfe.processamento.assinatura import AssinaturaA1
from pynfe.utils.flags import CODIGO_BRASIL
from decimal import Decimal
from datetime import datetime
from lxml import etree
from brazilfiscalreport.danfe import Danfe
from lxml import etree

from entities.mensagem_sqs import Venda
from services import s3, whatsapp
from services.parameters_store import get_parameter
from zoneinfo import ZoneInfo

def gerar_nota_fiscal(homologacao: bool, venda: Venda, numero_nf: int):

    try:
        certificado = s3.resgatar_certificado()
        senha = get_parameter("/certificado-digital")

        print("Numero NF: ", numero_nf)

        homologacao = False

        if homologacao:
           razao_social_emitente = 'NF-E EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR FISCAL'
           razao_social_cliente = 'NF-E EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR FISCAL'
           descricao_produto = 'NOTA FISCAL EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR FISCAL'
        else:
            razao_social_emitente = 'LUCAS GONCALVES DE SOUZA LTDA'
            razao_social_cliente = venda.cliente.nome
            descricao_produto = venda.produto.nome

            print("Razão social do emitente: ", razao_social_emitente)
            print("Razão social do cliente: ", razao_social_cliente)
            print("Descrição do produto: ", descricao_produto)

        emitente = configurar_emitente(razao_social_emitente)   
        print("Emitente configurado com sucesso")

        cliente = configurar_cliente(razao_social_cliente, venda) 
        print("Cliente configurado com sucesso")

        nota_fiscal = configurar_nota_fiscal(emitente, cliente, numero_nf, venda, descricao_produto)
        print("Nota fiscal configurada com sucesso")

        # serialização
        serializador = SerializacaoXML(_fonte_dados, homologacao=homologacao)
        nfe = serializador.exportar()
        print("Serialização realizada com sucesso")

        # assinatura
        a1 = AssinaturaA1(certificado, senha)
        xml = a1.assinar(nfe)
        print("Assinatura realizada com sucesso")

        # envio
        con = ComunicacaoSefaz('sp', certificado, senha, homologacao)
        
        # with open("xml_debug_nfe.xml", "w", encoding="utf-8") as f:
        #     f.write(etree.tostring(xml, encoding="unicode", pretty_print=True))
        
        envio = con.autorizacao(modelo='nfe', nota_fiscal=xml)
        print("Envio realizado com sucesso")
        print(envio)

        if envio[0] == 0:
          print('Sucesso ao gerar nota!')
          nota_fiscal = etree.tostring(envio[1], encoding="unicode").replace('\n','').replace('ns0:','').replace(':ns0', '')

          chave_acesso = obter_chave_acesso(nota_fiscal)
          print('Chave de acesso:', chave_acesso)

          #gerar_danfe(nota_fiscal, chave_acesso)
          return chave_acesso
        # em caso de erro o retorno será o xml de resposta da SEFAZ + NF-e enviada
        else:
        
          print('Erro:')
          print(envio[1].text) 
          whatsapp.notificar_erro(venda, envio[1].text)
          raise Exception("Erro ao gerar a nota fiscal")
    except Exception as e:
        print(f"Erro ao gerar a nota fiscal: {e}")
        raise Exception("Erro ao gerar a nota fiscal")

def configurar_emitente(razao_social: str):
    return Emitente(
        razao_social=razao_social,
        nome_fantasia='BE BEELINGUE',
        cnpj='55718651000103',                      # OK
        codigo_de_regime_tributario='1',            # OK
        inscricao_estadual='150878223115',          # OK
        inscricao_municipal='352273',               # OK
        cnae_fiscal='4761001',                      # OK
        endereco_logradouro='RUA ITAPIRA',          # OK
        endereco_numero='169',                      # OK
        endereco_bairro='PARQUE ERASMO ASSUNÇÃO',   # OK
        endereco_municipio='SANTO ANDRE',           # OK
        endereco_uf='SP',                           # OK
        endereco_cep='09271430',                    # OK
        endereco_pais=CODIGO_BRASIL                 # OK
    )

def configurar_cliente(razao_social: str, venda: Venda):
    return Cliente(
        razao_social=razao_social,
        tipo_documento='CPF',                       # OK
        email= venda.cliente.email,                 # OK 
        numero_documento=venda.cliente.documento,   # OK
        indicador_ie=9,                             # OK
        endereco_logradouro='RUA ITAPIRA',          # OK
        endereco_numero='169',                      # OK
        endereco_bairro='PARQUE ERASMO ASSUNCAO',   # OK
        endereco_municipio='SANTO ANDRE',           # OK
        endereco_uf='SP',                           # OK
        endereco_cep='09271430',                    # OK
        endereco_pais=CODIGO_BRASIL,                # OK
        endereco_telefone=venda.cliente.telefone,   # OK
    )


def configurar_nota_fiscal(emitente: Emitente, cliente: Cliente, numero_nf: int, venda: Venda, nome_produto: str):
    nota_fiscal = NotaFiscal(
    emitente=emitente,                                                      # OK
    cliente=cliente,                                                        # OK
    uf='SP',                                                                # OK
    natureza_operacao='VENDA',                                              # OK
    tipo_pagamento=definir_metodo_pagamento(venda.pagamento.metodo_pagamento),  # OK
    modelo=55,                                                              # OK
    serie='2',                                                              # OK
    numero_nf=str(numero_nf),                                               # OK
    data_emissao=parse_data_flexivel(venda.pagamento.data),
    data_saida_entrada=parse_data_flexivel(venda.pagamento.data),                            # OK
    tipo_documento=1,                                                       # OK
    municipio='3547809',                                                    # OK
    tipo_impressao_danfe=1,                                                 # OK
    forma_emissao='1',                                                      # OK
    cliente_final=1,                                                        # OK
    indicador_destino=1,                                                    # OK
    indicador_presencial=2,                                                 # OK
    finalidade_emissao='1',                                                 # OK
    processo_emissao='0',                                                   # OK
    transporte_modalidade_frete=9,                                          # OK
    informacoes_adicionais_interesse_fisco='Tributado na Faixa 1 do anexo I do Simples Nacional (Aliquota de 4%)',
    totais_tributos_aproximado=calcular_imposto(Decimal(str(venda.pagamento.valor_total))), # OK
    )

    # Produto
    nota_fiscal.adicionar_produto_servico(
        codigo=venda.produto.codigo,                                    # OK
        descricao=nome_produto,                                         # OK
        ncm='49019900',                                                 # OK
        cfop='5949',                                                    # OK
        unidade_comercial='UN',                                         # OK
        ean='SEM GTIN',                                                 # OK
        ean_tributavel='SEM GTIN',                                      # OK
        quantidade_comercial=Decimal('1'),                              # OK
        valor_unitario_comercial=Decimal(str(venda.pagamento.valor_total)), # OK
        valor_total_bruto=Decimal(str(venda.pagamento.valor_total)),        # OK
        unidade_tributavel='UN',                                        # OK
        quantidade_tributavel=Decimal('1'),                             # OK
        valor_unitario_tributavel=Decimal(str(venda.pagamento.valor_total)),# OK
        ind_total=1,                                                    # OK
        icms_modalidade='102',                                          # OK
        icms_origem=0,                                                  # OK
        icms_csosn='102',                                               # OK
        pis_modalidade='99',                                            # OK
        cofins_modalidade='99',                                         # OK
        valor_tributos_aprox=calcular_imposto(Decimal(str(venda.pagamento.valor_total))) # OK - PRECISA SER CALCULADO
        )

    # responsável técnico
    nota_fiscal.adicionar_responsavel_tecnico(
        cnpj='55718651000103',
        contato='BE BEELINGUE',
        email='mariabeatrizsouza.mb@gmail.com',
        fone='11961864945'
    )





def calcular_imposto(valor):
    """
    Calcula 4% de um valor dado e retorna como Decimal.

    Args:
        valor (Decimal): O valor sobre o qual será calculado o percentual.

    Returns:
        Decimal: O resultado do cálculo de 4% do valor.
    """
    # Certifique-se de que o valor está no tipo Decimal
    valor_decimal = Decimal(valor)
    # Calcula 4% do valor
    resultado = valor_decimal * Decimal('0.04')
    # Retorna o resultado com duas casas decimais
    return resultado.quantize(Decimal('0.01'))

def definir_metodo_pagamento(metodo: str):
    print("Metodo de pagamento: ", metodo)

    if metodo == "pix":
      return 3
    else:
       return 17
    
import xml.etree.ElementTree as ET

def obter_chave_acesso(xml_string):
    """
    Extrai a chave de acesso (chNFe) de um XML de NF-e.

    Args:
        xml_string (str): O XML da NF-e como string.

    Returns:
        str: A chave de acesso encontrada ou None se não for encontrada.
    """
    # Define o namespace utilizado no XML
    namespaces = {'nfe': 'http://www.portalfiscal.inf.br/nfe'}
    
    # Parse o XML
    root = ET.fromstring(xml_string)

    # Tenta encontrar a chave de acesso no atributo "Id" dentro de <infNFe>
    inf_nfe = root.find('.//nfe:infNFe', namespaces)
    if inf_nfe is not None:
        chave_acesso = inf_nfe.attrib.get('Id', '')
        if chave_acesso.startswith('NFe'):  # Remove o prefixo "NFe" se presente
            return chave_acesso[3:]

    # Se não foi encontrada no atributo "Id", tenta buscar diretamente em <chNFe>
    ch_nfe = root.find('.//nfe:chNFe', namespaces)
    if ch_nfe is not None:
        return ch_nfe.text

    return None

def gerar_danfe(nota_fiscal_xml: str, chave_acesso: str):
   temp_dir = tempfile.gettempdir()
   
   danfe = Danfe(xml=nota_fiscal_xml)
   danfe.output(f'{temp_dir}/output_danfe.pdf')

   with open(f'{temp_dir}/output_danfe.pdf', 'rb') as arquivo:
            s3.salvar_objeto(f"danfe/{chave_acesso}.pdf", arquivo, 'application/pdf')

def parse_data_flexivel(data_str: str) -> datetime:
    formatos_possiveis = ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"]
    
    for formato in formatos_possiveis:
        try:
            return datetime.strptime(data_str, formato)
        except ValueError:
            continue
    
    raise ValueError(f"Formato de data inválido: {data_str}")
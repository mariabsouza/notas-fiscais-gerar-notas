import boto3
import tempfile


def resgatar_certificado():

    s3 = boto3.client('s3', 
                       region_name="us-east-2")

    try:
        bucket_name = "notas-fiscais-vendas"
        object_key = "certificado/certificado.pfx"
        temp_dir = tempfile.gettempdir()
        local_path = f"{temp_dir}/certificado.pfx"  # Caminho temporário para salvar o arquivo

        # Resgatar o objeto do bucket S3
        response = s3.get_object(Bucket=bucket_name, Key=object_key)

        # Salvar o conteúdo binário no diretório temporário
        with open(local_path, 'wb') as arquivo_binario:
            arquivo_binario.write(response['Body'].read())

        print(f"Certificado salvo temporariamente em: {local_path}")
        return local_path
    
    except Exception as e:
        print(f"Erro ao resgatar o objeto certificado.pfx do bucket notas-fiscais-vendas: {e}")
        return None

def salvar_objeto(object_key, conteudo, content_type):

    s3 = boto3.client('s3', 
                       region_name="us-east-2")

    try:
        s3.put_object(
            Bucket="notas-fiscais-vendas",
            Key=object_key,
            Body=conteudo,
            ContentType=content_type
        )
        print(f"Objeto {object_key} salvo no bucket notas-fiscais-vendas com sucesso!")
        return True
    except Exception as e:
        print(f"Erro ao salvar o objeto {object_key} no bucket notas-fiscais-vendas: {e}")
        return False

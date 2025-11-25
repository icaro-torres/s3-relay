import json
import boto3
import os

def lambda_handler(event, context):
    s3_client = boto3.client('s3')
    ses_client = boto3.client('ses')
    
    try:
        record = event['Records'][0]
        bucket_name = record['s3']['bucket']['name']
        file_key = record['s3']['object']['key']
        
        print(f"Arquivo recebido: {file_key} no bucket {bucket_name}")

        response = s3_client.get_object(Bucket=bucket_name, Key=file_key)
        file_content = response['Body'].read().decode('utf-8')
        
        dados_json = json.loads(file_content)
        
        print(f"Dados lidos: {dados_json}")

        destinatario = dados_json.get('email')
        mensagem_usuario = dados_json.get('message', 'Sem mensagem')
        nome_usuario = dados_json.get('name', 'Alguém')

        if not destinatario:
            print("Erro: E-mail não encontrado no JSON.")
            return

        remetente = os.environ['SENDER_EMAIL']

        assunto = f"Nova mensagem de {nome_usuario}"
        corpo_email = f"Olá,\n\nVocê recebeu uma mensagem via S3 Relay:\n\n'{mensagem_usuario}'\n\nArquivo processado: {file_key}"

        ses_client.send_email(
            Source=remetente,
            Destination={'ToAddresses': [destinatario]},
            Message={
                'Subject': {'Data': assunto},
                'Body': {'Text': {'Data': corpo_email}}
            }
        )
        
        print(f"E-mail enviado para {destinatario}")

    except Exception as e:
        print(f"Erro ao processar: {str(e)}")
        raise e
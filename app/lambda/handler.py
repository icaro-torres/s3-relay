import json
import boto3
import urllib.parse

print("--- Carregando função Lambda ---")

s3 = boto3.client('s3')

def lambda_handler(event, context):
    print("Evento recebido: ", json.dumps(event))

    try:
        bucket = event['Record'][0]['s3']['bucket']['name']
        key = urllib.parse.unquote_plus(event['Records'][0]['s3']['object']['key'], encoding='utf-8')
        print('Novo arquivo detectado: {} (no bucket: {})'.format(key, bucket))

    except Exception as e:
        print('Erro ao extrair dados do evento S3. Verifique o JSON do evento.')
        print(e)
        return
    
    try:
        response = s3.get_object(Bucket=bucket, Key=key)
        content = response['Body'].read().decode('utf-8')
        data = json.loads(content)

        print('--- CONTEÚDO DO ARQUIVO ---')
        print(data)
        print('Nome do Remetente: {}'.format(data.get('submitterName')))
        print('---------------------------')

    except Exception as e:
        print('Erro ao baixar ou processar o arquivo {} do S3'.format(key))
        print(e)
        return
    
    return {
        'statusCode': 200,
        'body': json.dumps('Arquivro processado com sucesso!')
    }
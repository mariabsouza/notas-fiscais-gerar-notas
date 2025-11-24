import boto3

def get_parameter(name, with_decryption=False):

    ssm = boto3.client("ssm", 
                       region_name="us-east-2")  
    
    response = ssm.get_parameter(Name=name, WithDecryption=with_decryption)
    return response["Parameter"]["Value"]


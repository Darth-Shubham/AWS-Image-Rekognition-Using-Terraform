import json
import boto3
import base64

rekognition = boto3.client("rekognition")
bedrock_runtime = boto3.client("bedrock-runtime")

def lambda_handler(event, context):

    core_headers = {
        "Access-Control-Allow-Origin": "https://Your-Domain",
        "Access-Control-Allow-Headers": "Content-Type",
        "Access-Control-Allow-Methods": "OPTIONS,POST"
    }

    try:
        body = json.loads(event.get("body", "{}"))
        image_base64 = body.get("image")

        if not image_base64:
            return {
                "statusCode": 400,
                "headers": core_headers,
                "body": json.dumps({"errors": "No image provided"})
            }
        
        image_bytes = base64.b64decode(image_base64)

        rekognition_response = rekognition.detect_labels(
            Image={"Bytes": image_bytes},
            MaxLabels=10,
            MinConfidence=80
        )

        labels = [label["Name"] for label in rekognition_response["Labels"]]

        if not labels:
            return{
                "statusCode": 200,
                "headers": core_headers,
                "body": json.dumps({
                    "labels": [],
                    "description": "No Labels Found."
                })
            }
            
    
        prompt = (
            f"Based on these labels {'. '.join(labels)}. "
            f"Generate ONE clean and natural English sentence describing the imamge."
        )

        bedrock_payload = {
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": 100,
            "temperature": 0.5,
            "top_p": 0.9
        }

        bedrock_response = bedrock_runtime.invoke_model(
            body=json.dumps(bedrock_payload),
            modelId="mistral.ministral-3-8b-instruct",
            contentType="application/json",
            accept="application/json"
        )

        response_body = json.loads(
            bedrock_response["body"].read()
        )

        description = response_body["choices"][0]["message"]["content"]

        return {
            "statusCode": 200,
            "headers": core_headers,
            "body": json.dumps({
                "labels": labels,
                "description": description
            })
        }

    except Exception as ex:
        print("ERROR: Internal server error")
        return {
            "statusCode": 500,
            "headers": core_headers,
            "body": json.dumps({
                "error": "Internal server error",
            })
        }
    
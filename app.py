import json
import boto3
import os
from botocore.exceptions import ClientError

TABLE_NAME = os.environ.get('TABLE_NAME')
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(TABLE_NAME)

def lambda_handler(event, context):
    path = event.get('resource', '')
    method = event.get('httpMethod', '')
    item_id = "ITEM#101"

    # --- ROUTE 1: POST /reset ---
    if path == "/reset" and method == "POST":
        try:
            # 1. Reset primary inventory to 50
            table.put_item(
                Item={
                    'PK': item_id,
                    'Stock': 50,
                    'ItemName': 'Wireless Earbuds Pro'
                }
            )
            
            # 2. Clear old orders using basic delete operations
            response = table.scan()
            items_to_delete = [item for item in response.get('Items', []) if item['PK'].startswith('ORDER#')]
            
            for item in items_to_delete:
                table.delete_item(Key={'PK': item['PK']})

            return {
                "statusCode": 200,
                "headers": {
                    "Content-Type": "application/json",
                    "Access-Control-Allow-Origin": "*"
                },
                "body": json.dumps({"status": "RESET_SUCCESS", "message": "Stock reset to 50 and order history purged successfully!"})
            }
        except Exception as e:
            return {
                "statusCode": 500,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": str(e)})
            }

    # --- ROUTE 2: GET /inventory ---
    elif path == "/inventory" and method == "GET":
        try:
            response = table.get_item(Key={'PK': item_id})
            item = response.get('Item', {})
            current_stock = int(item.get('Stock', 0))
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"itemId": item_id, "stock": current_stock})
            }
        except Exception as e:
            return {"statusCode": 500, "body": json.dumps({"error": str(e)})}

    # --- ROUTE 3: POST /buy ---
    elif path == "/buy" and method == "POST":
        try:
            body = json.loads(event.get('body', '{}')) if isinstance(event.get('body'), str) else event.get('body', {})
        except Exception:
            body = {}
        user_id = body.get('userId', 'anonymous_user')
        
        existing_order = table.get_item(Key={'PK': f"ORDER#{user_id}"})
        if 'Item' in existing_order:
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"status": "ALREADY_PROCESSED", "message": f"Order was already securely processed for {user_id}!"})
            }

        try:
            table.update_item(
                Key={'PK': item_id},
                UpdateExpression="SET Stock = Stock - :dec",
                ConditionExpression="Stock > :zero",
                ExpressionAttributeValues={':dec': 1, ':zero': 0}
            )
            table.put_item(Item={'PK': f"ORDER#{user_id}", 'Status': 'CONFIRMED', 'ItemId': item_id})
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"status": "SUCCESS", "message": f"Stock updated automatically for {user_id}!"})
            }
        except ClientError as e:
            if e.response['Error']['Code'] == "ConditionalCheckFailedException":
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                    "body": json.dumps({"status": "REJECTED", "message": "Sold out!"})
                }
            return {"statusCode": 500, "headers": {"Content-Type": "application/json"}, "body": json.dumps({"status": "ERROR", "message": str(e)})}
            
    return {"statusCode": 404, "body": json.dumps({"message": "Not Found"})}
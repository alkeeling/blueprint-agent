import json
import os

import boto3

TABLE_NAME = os.environ.get("TABLE_NAME", "BlueprintSessions")

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    """
    Lambda entrypoint for GET /session

    Expected query string:
      /session?session_id=abc123
    """
    params = event.get("queryStringParameters") or {}
    session_id = params.get("session_id")

    if not session_id:
        return _response(400, {"error": "Missing 'session_id' query parameter"})

    try:
        result = table.get_item(Key={"session_id": session_id})
        item = result.get("Item")
    except Exception as e:
        print(f"Error reading from DynamoDB: {e}")
        return _response(500, {"error": "Failed to read session"})

    if not item:
        return _response(404, {"error": "Session not found"})

    return _response(200, item)


def _response(status_code: int, body: dict):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps(body),
    }

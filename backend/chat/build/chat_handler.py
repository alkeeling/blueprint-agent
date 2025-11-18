import json
import os
import uuid
from datetime import datetime

import boto3
import openai

# DynamoDB table name is passed via environment variable in Lambda
TABLE_NAME = os.environ.get("TABLE_NAME", "BlueprintSessions")

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    """
    Lambda entrypoint for POST /chat

    Expected JSON body:
      {
        "message": "User message here",
        "session_id": "optional-session-id"
      }
    """
    try:
        body = json.loads(event.get("body", "{}"))
    except json.JSONDecodeError:
        return _response(400, {"error": "Invalid JSON body"})

    message = body.get("message")
    if not message:
        return _response(400, {"error": "Missing 'message' in request body"})

    session_id = body.get("session_id") or str(uuid.uuid4())

    # --- OpenAI call (we will wire this to Secrets Manager later) ---
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        # For early testing, we just fake a reply if there is no key yet
        assistant_reply = (
            "Backend is running, but OPENAI_API_KEY is not configured yet. "
            "Once the key and Secrets Manager are set up, this will call OpenAI."
        )
    else:
        openai.api_key = api_key

        completion = openai.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": message},
            ],
        )

        assistant_reply = completion.choices[0].message.content

    # Build session record for DynamoDB
    item = {
        "session_id": session_id,
        "last_updated": datetime.utcnow().isoformat() + "Z",
        "last_user_message": message,
        "last_assistant_reply": assistant_reply,
        # room for more fields later
    }

    # Write to DynamoDB (this will only work once the table exists in AWS)
    try:
        table.put_item(Item=item)
    except Exception as e:
        # Log but don't fail the whole request
        print(f"Error writing to DynamoDB: {e}")

    return _response(
        200,
        {
            "reply": assistant_reply,
            "session": item,
        },
    )


def _response(status_code: int, body: dict):
    """Helper to return API Gateway–compatible responses."""
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",  # we will tighten later
        },
        "body": json.dumps(body),
    }

import hashlib
import hmac
import os

from dotenv import load_dotenv
from flask import Flask, request

app = Flask(__name__)
load_dotenv()

events = set()


def is_from_duffel(raw_body, signature_header, secret):
    if not signature_header:
        return False
    try:
        split_header = signature_header.split(",")
        timestamp = split_header[0].split("=")[1]
        signature = split_header[1].split("=")[1]
    except (IndexError, ValueError):
        return False
    message = timestamp.encode() + b"." + raw_body
    calculated_signature = hmac.new(
        bytes(secret, "utf-8"), message, hashlib.sha256
    ).hexdigest()
    if hmac.compare_digest(calculated_signature, signature):
        return True
    return False


@app.route("/webhooks", methods=["POST"])
def handle_duffel_event():
    print("Signature:", request.headers.get("X-Duffel-Signature"))
    print(request.json)
    valid_request = is_from_duffel(
        request.get_data(),
        request.headers.get("X-Duffel-Signature"),
        os.getenv("WEBHOOK_SECRET"),
    )
    print(f"Is from Duffel: {valid_request}")
    if valid_request:
        if request.json["idempotency_key"] not in events:
            events.add(request.json["idempotency_key"])
            print("Emailing the customer...")
        else:
            print("Duplicate event received, ignoring...")
        return "Webhook is verified and from Duffel.", 200
    else:
        return "Webhook is not verified or not from Duffel.", 400


if __name__ == "__main__":
    app.run(port=5000)

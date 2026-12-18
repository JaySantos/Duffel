import json
import os

import requests
from dotenv import load_dotenv


def create_webhook():
    load_dotenv()

    headers = {
        "Accept-Encoding": "gzip",
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Duffel-Version": "v2",
        "Authorization": f"Bearer {os.getenv('API_KEY')}",
    }

    data = {
        "data": {
            "url": "https://nation-drawing-society-watched.trycloudflare.com/webhooks",
            "events": ["order.created", "order.airline_initiated_change_detected"],
        }
    }

    try:
        result = requests.post(
            "https://api.duffel.com/air/webhooks",
            json=data,
            headers=headers,
            timeout=130,
        )
        print(json.dumps(result.json(), indent=2))
    except requests.exceptions.Timeout as e:
        print(f"!!! TIMEOUT: {e}")
        return


create_webhook()

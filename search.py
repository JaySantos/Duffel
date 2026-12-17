import os
from datetime import datetime

import requests
from dotenv import load_dotenv


def search():
    load_dotenv()
    query = {
        "data": {
            "slices": [
                {"origin": "LHR", "destination": "JFK", "departure_date": "2027-01-01"},
            ],
            "passengers": [{"type": "adult"}],
            "cabin_class": "economy",
        }
    }
    headers = {
        "Accept-Encoding": "gzip",
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Duffel-Version": "v2",
        "Authorization": f"Bearer {os.getenv('API_KEY')}",
    }
    result = requests.post(
        "https://api.duffel.com/air/offer_requests",
        json=query,
        headers=headers,
    )
    print(result.status_code)
    if result.status_code >= 400:
        print(f"Error: {result.json()}")
        return
    # print(f"Number of offers: {len(result.json()['data']['offers'])}")
    filtered_offers = [
        offer
        for offer in result.json()["data"]["offers"]
        if offer["owner"]["iata_code"] == "ZZ"
    ]
    for offer in filtered_offers:
        print(
            f"ID: {offer['id']}, Airline Name: {offer['owner']['name']}, Total Price: {offer['total_amount']} {offer['total_currency']}, Valid until {datetime.fromisoformat(offer['expires_at']).strftime('%Y-%m-%d %H:%M:%S')}"
        )
        output = {
            "id": offer["id"],
            "airline_name": offer["owner"]["name"],
            "price": offer["total_amount"],
            "total_currency": offer["total_currency"],
            "expires_at": datetime.fromisoformat(offer["expires_at"]).strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
        }
        return output


search()

import os
from datetime import datetime

import requests
from dotenv import load_dotenv


def search(origin, destination):
    load_dotenv()
    query = {
        "data": {
            "slices": [
                {
                    "origin": origin,
                    "destination": destination,
                    "departure_date": "2027-01-01",
                },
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
    # print(result.status_code)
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
        # print(
        #     f"ID: {offer['id']}, Airline Name: {offer['owner']['name']}, Total Price: {offer['total_amount']} {offer['total_currency']}, Valid until {datetime.fromisoformat(offer['expires_at']).strftime('%Y-%m-%d %H:%M:%S')}"
        # )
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


def search_single_offer(id):
    load_dotenv()
    headers = {
        "Accept-Encoding": "gzip",
        "Accept": "application/json",
        "Duffel-Version": "v2",
        "Authorization": f"Bearer {os.getenv('API_KEY')}",
    }
    result = requests.get(
        f"https://api.duffel.com/air/offers/{id}",
        headers=headers,
    )
    # print(result.status_code)
    # if result.status_code >= 400:
    #     if result.json()["errors"][0]["code"] == 'offer_no_longer_awailable':
    #         return
    #     # print(result.json())
    #     print(f"Error: {result.json()['errors'][0]['message']}")
    #     return
    return result.json()


# output_1 = search("LGW", "LHR")
# output_2 = search_single_offer(output_1["id"])
# if output_2 is not None:
#     if output_1["price"] != output_2["data"]["total_amount"]:
#         print(
#             f"Price mismatch: Offer 1 price is {output_1['price']} {output_1['total_currency']}, Offer 2 price is {output_2['data']['total_amount']} {output_2['data']['total_currency']}"
#         )


def check_offer(saved_offer):
    output_2 = search_single_offer(saved_offer["id"])
    if output_2.get("errors") is not None:
        if output_2["errors"][0]["code"] == "offer_no_longer_available":
            return "gone"
        elif output_2["errors"][0]["code"] == "not_found":
            return "not found"
        else:
            return f"Unexpected error: {output_2['errors'][0]['message']}"
    if output_2 is not None:
        if saved_offer["price"] != output_2["data"]["total_amount"]:
            return "changed"
        else:
            return "same"


# single_function("LHR", "JFK")
# single_function("LHR", "STN")
# single_function("LGW", "LHR")

for origin, destination in [("LHR", "JFK"), ("LHR", "STN"), ("LGW", "LHR")]:
    saved_offer = search(origin, destination)
    result = check_offer(saved_offer)
    print(origin, destination, "->", result)

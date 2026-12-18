import os
import time

import requests
from dotenv import load_dotenv

from single_function import check_offer, search


def order(order_details):
    load_dotenv()
    query = {
        "data": {
            "type": "instant",
            "selected_offers": [order_details["offer_id"]],
            "payments": [
                {
                    "type": "balance",
                    "currency": order_details["currency"],
                    "amount": str(order_details["amount"]),
                }
            ],
            "passengers": [
                {
                    "title": order_details["passenger_title"],
                    "phone_number": "+442080160509",
                    "id": order_details["passenger_id"],
                    "given_name": order_details["passenger_given_name"],
                    "gender": order_details["passenger_gender"],
                    "family_name": order_details["passenger_family_name"],
                    "email": order_details["passenger_email"],
                    "born_on": order_details["passenger_dob"],
                }
            ],
        }
    }
    headers = {
        "Accept-Encoding": "gzip",
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Duffel-Version": "v2",
        "Authorization": f"Bearer {os.getenv('API_KEY')}",
    }
    try:
        result = requests.post(
            "https://api.duffel.com/air/orders",
            json=query,
            headers=headers,
            timeout=130,
        )
    except requests.exceptions.Timeout as e:
        print(f"!!! TIMEOUT: {e}")
        order_info = check_order_status(order_details["offer_id"])
        return order_info

    if (
        result.status_code == 502
        or result.status_code == 504
        or result.status_code == 500
    ):
        print(
            f"!!! 502 {result.json()['errors'][0]['code']} --- {result.json()['meta']['request_id']}"
        )
        order_info = check_order_status(order_details["offer_id"])
        return order_info
    if result.status_code >= 400:
        return f"Not booked, please try again. Error: {result.json()['errors'][0]['message']}"
    order_info = {
        "order_id": result.json()["data"]["id"],
        "booking_reference": result.json()["data"]["booking_reference"],
    }
    return order_info


def find_order_by_offer_id(offer_id):
    load_dotenv()

    headers = {
        "Accept-Encoding": "gzip",
        "Accept": "application/json",
        "Duffel-Version": "v2",
        "Authorization": f"Bearer {os.getenv('API_KEY')}",
    }

    result = requests.get(
        f"https://api.duffel.com/air/orders?offer_id={offer_id}",
        headers=headers,
        timeout=130,
    )
    print(result.status_code)
    # print(json.dumps(result.json(), indent=2))
    if result.json()["data"]:
        print("Order found!")
        order_info = {
            "order_id": result.json()["data"][0]["id"],
            "booking_reference": result.json()["data"][0]["booking_reference"],
        }
        return order_info
    else:
        print("Order not found yet...")


def check_order_status(offer_id):
    total_wait_time = 0
    while total_wait_time < 30:
        time.sleep(3)
        total_wait_time += 3
        order_info = find_order_by_offer_id(offer_id)
        if order_info is not None:
            return order_info
    return f"Order for offer {offer_id} not found after waiting for {total_wait_time} seconds. Please check later."


# saved_offer = search("LHR", "JFK")  # OK
saved_offer = search("LHR", "LTN")  # OK
# saved_offer = search("LHR", "LGW")  # Airline Unknown
# find_order_by_offer_id("off_035GNzX8D2jsQUkl7OATEO")
result = check_offer(saved_offer)
if result == "same":
    order_details = {
        "offer_id": saved_offer["id"],
        "amount": saved_offer["price"],
        "currency": saved_offer["total_currency"],
        "passenger_id": saved_offer["passenger_id"],
        "passenger_title": "mr",
        "passenger_given_name": "Joe",
        "passenger_family_name": "Estevez",
        "passenger_email": "joe.estevez@heinetwork.com",
        "passenger_dob": "1987-07-24",
        "passenger_gender": "m",
    }
    order_info = order(order_details)
    if "order_id" in order_info:
        print(
            f"Order ID: {order_info['order_id']}, Booking Reference: {order_info['booking_reference']}"
        )
    else:
        print(order_info)
else:
    print(result)

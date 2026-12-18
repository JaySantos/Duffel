import os
from datetime import datetime

import requests
from dotenv import load_dotenv

load_dotenv()


def describe(lead_string, data):
    print(
        f"{lead_string} {data['origin']} -> {data['destination']} departs {data['departing_at']} and arrives at {data['arriving_at']}"
    )


def request_user_input(actions):
    labels = {}
    options = {}
    user_prompt = ""
    for action in actions:
        if action == "accept":
            labels["accept"] = "Accept the change"
            # user_prompt += "1. Accept the change\n"
        elif action == "change":
            labels["change"] = "Change the flight"
            # user_prompt += "2. Change the flight\n"
        elif action == "cancel":
            labels["cancel"] = "Cancel the flight"
            # user_prompt += "3. Cancel the flight\n"
    for action in actions:
        if action in labels:
            number = str(len(options) + 1)
            options[number] = action
            user_prompt += f"{number}. {labels[action]}\n"

    choice = ""
    while choice not in options:
        choice = input(user_prompt + "Choose an option: ").strip()
    action = options[choice]
    print(f"You chose: {action}")
    return action


def print_change_info(latest_change):
    before = latest_change["removed"][0]
    after = latest_change["added"][0]
    before_info = {
        "origin": before["origin"]["iata_code"],
        "destination": before["destination"]["iata_code"],
        "departing_at": before["segments"][0]["departing_at"],
        "arriving_at": before["segments"][-1]["arriving_at"],
    }
    after_info = {
        "origin": after["origin"]["iata_code"],
        "destination": after["destination"]["iata_code"],
        "departing_at": after["segments"][0]["departing_at"],
        "arriving_at": after["segments"][-1]["arriving_at"],
    }
    print("*** YOUR FLIGHT HAS CHANGED ***")
    describe("BEFORE", before_info)
    describe("AFTER", after_info)
    print("What would you like to do? (Please enter the number of your choice)")
    return


def check_order_changes(order_id):
    headers = {
        "Accept-Encoding": "gzip",
        "Accept": "application/json",
        "Duffel-Version": "v2",
        "Authorization": f"Bearer {os.getenv('API_KEY')}",
    }

    result = requests.get(
        f"https://api.duffel.com/air/airline_initiated_changes?order_id={order_id}",
        headers=headers,
        timeout=130,
    )
    if result.json()["data"]:
        items = result.json()["data"]
        latest_change = max(
            items, key=lambda item: datetime.fromisoformat(item["created_at"])
        )
        # print(latest_change["available_actions"])
        # print(json.dumps(result.json(), indent=2))
        # change = result.json()["data"][-1]

        return latest_change

    else:
        print(f"No changes found for order {order_id}")
    return


def accept_order_changes(change_id):
    headers = {
        "Accept-Encoding": "gzip",
        "Accept": "application/json",
        "Duffel-Version": "v2",
        "Authorization": f"Bearer {os.getenv('API_KEY')}",
    }

    result = requests.post(
        f"https://api.duffel.com/air/airline_initiated_changes/{change_id}/actions/accept",
        headers=headers,
        timeout=130,
    )
    print(f"LATEST CHANGE ACTION TAKEN AFTER {result.json()['data']['action_taken']}")
    return


latest_change = check_order_changes("ord_0000BDZeoctUArOAW8jh32")
if latest_change is not None:
    print(f"LATEST CHANGE ACTION TAKEN BEFORE {latest_change['action_taken']}")
    print_change_info(latest_change)
    action = request_user_input(latest_change["available_actions"])
    if action == "accept":
        accept_order_changes(latest_change["id"])
    else:
        print("Not supported yet...")

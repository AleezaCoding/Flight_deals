import os
import requests
from dotenv import load_dotenv

load_dotenv()

SHEETY_PRICES_ENDPOINT = os.environ["SHEETY_PRICES_ENDPOINT"]
SHEETY_USERNAME = os.environ["SHEETY_USERNAME"]
SHEETY_PASSWORD = os.environ["SHEETY_PASSWORD"]


class DataManager:
    # This class is responsible for talking to the Google Sheet.

    def __init__(self):
        self._user = SHEETY_USERNAME
        self._password = SHEETY_PASSWORD
        self.prices_endpoint = SHEETY_PRICES_ENDPOINT
        self.destination_data = {}

    def get_destination_data(self):
        response = requests.get(
            url=self.prices_endpoint,
            auth=(self._user, self._password)
        )
        response.raise_for_status()
        data = response.json()
        self.destination_data = data["prices"]
        return self.destination_data

    def update_lowest_price(self, row_id, new_price):
        put_endpoint = f"{self.prices_endpoint}/{row_id}"
        update_body = {
            "price": {
                "lowestPrice": new_price
            }
        }
        response = requests.put(
            url=put_endpoint,
            json=update_body,
            auth=(self._user, self._password)
        )
        response.raise_for_status()
        return response.json()
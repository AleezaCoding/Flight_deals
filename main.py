import requests_cache

requests_cache.install_cache(
    "flight_cache",
    backend="sqlite",
    expire_after=3600,
    urls_expire_after={
        "*sheety.co*": 0,       # never cache Sheety responses, always get fresh sheet data
    },
)

from pprint import pprint
from datetime import datetime, timedelta

from data_manager import DataManager
from flight_search import FlightSearch
from flight_data import find_cheapest_flight

# TODO: Twilio verification pending -- uncomment below once verified
# from notification_manager import NotificationManager

ORIGIN_CITY_IATA = "LHR"

# ==================== Read Sheet Data ====================
data_manager = DataManager()
sheet_data = data_manager.get_destination_data()
pprint(sheet_data)

# ==================== Set the Dates ====================
tomorrow = datetime.now() + timedelta(days=1)
six_month_from_today = datetime.now() + timedelta(days=6 * 30)

# ==================== Check Flights for Every City in the Sheet ====================
flight_search = FlightSearch()
# notification_manager = NotificationManager()  # TODO: uncomment once Twilio is verified

for city in sheet_data:
    print(f"Checking flights for {city['city']}...")

    flights = flight_search.check_flights(
        origin_city_code=ORIGIN_CITY_IATA,
        destination_city_code=city["iataCode"],
        from_time=tomorrow,
        to_time=six_month_from_today,
    )

    cheapest_flight = find_cheapest_flight(
        flights,
        return_date=six_month_from_today.strftime("%Y-%m-%d")
    )

    print(f"{city['city']}: GBP {cheapest_flight.price}")

    if cheapest_flight.price == "N/A":
        print(f"No flights found for {city['city']}.")
        continue

    if cheapest_flight.price < city["lowestPrice"]:
        print(f"Lower price flight found to {city['city']}!")

        data_manager.update_lowest_price(
            row_id=city["id"],
            new_price=cheapest_flight.price
        )

        message = (
            f"Low price alert! Only GBP {cheapest_flight.price} to fly from "
            f"{cheapest_flight.origin_airport} to {cheapest_flight.destination_airport}, "
            f"on {cheapest_flight.out_date} until {cheapest_flight.return_date}."
        )

        print(f"[Notification skipped - Twilio not set up yet] Would send: {message}")
        # notification_manager.send_sms(message)  # TODO: uncomment once Twilio is verified
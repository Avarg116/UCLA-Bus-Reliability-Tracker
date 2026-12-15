import os
import time

import pandas as pd
import requests
from google.transit import gtfs_realtime_pb2

REGION = "CA558DDC-D7F2-4B48-9CAC-DEEA1134F820"
TRIP_UPDATES_URL = f"https://uclabruinbus.tripshot.com/v1/gtfs/realtime/tripUpdate/{REGION}"
VEHICLES_URL = f"https://uclabruinbus.tripshot.com/v1/gtfs/realtime/vehiclePosition/{REGION}"

def get_feed(url):
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.ParseFromString(requests.get(url, timeout=10).content)
    return feed

os.makedirs("data", exist_ok=True)
predictions = []
vehicles = []

for i in range(120):
    polled_at = int(time.time())

    for entity in get_feed(TRIP_UPDATES_URL).entity:
        trip = entity.trip_update
        for stop in trip.stop_time_update:
            predictions.append([polled_at, trip.trip.trip_id, stop.stop_sequence, stop.stop_id, stop.arrival.time])

    for entity in get_feed(VEHICLES_URL).entity:
        bus = entity.vehicle
        status = gtfs_realtime_pb2.VehiclePosition.VehicleStopStatus.Name(bus.current_status)
        vehicles.append([polled_at, bus.vehicle.label, bus.trip.trip_id, bus.stop_id, status])

    pd.DataFrame(predictions, columns=["polled_at", "trip_id", "stop_sequence", "stop_id", "arrival_time"]).to_csv("data/predictions.csv", index=False)
    pd.DataFrame(vehicles, columns=["polled_at", "vehicle_label", "trip_id", "stop_id", "status"]).to_csv("data/vehicles.csv", index=False)
    print(i, len(predictions), "predictions", len(vehicles), "buses")
    time.sleep(30)

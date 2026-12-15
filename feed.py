import io
import time
import zipfile

import pandas as pd
import requests
from google.transit import gtfs_realtime_pb2

# UCLA BruinBus feeds (TripShot).
REGION = "CA558DDC-D7F2-4B48-9CAC-DEEA1134F820"
STATIC_URL = f"https://uclabruinbus.tripshot.com/v1/gtfs.zip?regionId={REGION}"
TRIP_UPDATES_URL = f"https://uclabruinbus.tripshot.com/v1/gtfs/realtime/tripUpdate/{REGION}"
VEHICLES_URL = f"https://uclabruinbus.tripshot.com/v1/gtfs/realtime/vehiclePosition/{REGION}"

def get_feed(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.ParseFromString(response.content)
    return feed

gtfs = zipfile.ZipFile(io.BytesIO(requests.get(STATIC_URL, timeout=30).content))
routes = pd.read_csv(gtfs.open("routes.txt"))
trips = pd.read_csv(gtfs.open("trips.txt")).merge(routes, on="route_id")
stops = pd.read_csv(gtfs.open("stops.txt"))

route_of_trip = dict(zip(trips["trip_id"], trips["route_long_name"]))
stop_name = dict(zip(stops["stop_id"], stops["stop_name"]))
print("routes:", routes["route_long_name"].tolist())

# predicted arrival at each trip's next stop.
feed = get_feed(TRIP_UPDATES_URL)
print(f"\n{len(feed.entity)} trips")
for entity in feed.entity:
    trip = entity.trip_update
    if not trip.stop_time_update:
        continue
    next_stop = trip.stop_time_update[0]
    minutes = (next_stop.arrival.time - time.time()) / 60
    print(route_of_trip.get(trip.trip.trip_id), "->", stop_name.get(next_stop.stop_id), f"in {minutes:.1f} min")

# where each bus is.
feed = get_feed(VEHICLES_URL)
print(f"\n{len(feed.entity)} buses")
for entity in feed.entity:
    bus = entity.vehicle
    status = gtfs_realtime_pb2.VehiclePosition.VehicleStopStatus.Name(bus.current_status)
    print(bus.vehicle.label, route_of_trip.get(bus.trip.trip_id), status, stop_name.get(bus.stop_id))

print("\n", feed.entity[0])

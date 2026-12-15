import os
import time

import psycopg
import requests
from google.transit import gtfs_realtime_pb2

REGION = "CA558DDC-D7F2-4B48-9CAC-DEEA1134F820"
TRIP_UPDATES_URL = f"https://uclabruinbus.tripshot.com/v1/gtfs/realtime/tripUpdate/{REGION}"
VEHICLES_URL = f"https://uclabruinbus.tripshot.com/v1/gtfs/realtime/vehiclePosition/{REGION}"
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://bus:bus@localhost:5436/bus")

def get_feed(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.ParseFromString(response.content)
    return feed

def poll():
    now = int(time.time())

    with psycopg.connect(DATABASE_URL) as conn:
        for entity in get_feed(TRIP_UPDATES_URL).entity:
            trip = entity.trip_update
            for stop in trip.stop_time_update:
                if now < stop.arrival.time < now + 1800:
                    conn.execute(
                        "insert into predictions values (to_timestamp(%s), %s, %s, %s, to_timestamp(%s)) on conflict do nothing",
                        (now, trip.trip.trip_id, stop.stop_sequence, stop.stop_id, stop.arrival.time),
                    )

        for entity in get_feed(VEHICLES_URL).entity:
            bus = entity.vehicle
            status = gtfs_realtime_pb2.VehiclePosition.VehicleStopStatus.Name(bus.current_status)
            conn.execute(
                "insert into vehicles values (to_timestamp(%s), %s, %s, %s, %s) on conflict do nothing",
                (now, bus.vehicle.label, bus.trip.trip_id, bus.stop_id, status),
            )

while True:
    try:
        poll()
        print("saved poll", time.strftime("%H:%M:%S"))
    except Exception as e:
        print("poll failed:", e)
    time.sleep(30)

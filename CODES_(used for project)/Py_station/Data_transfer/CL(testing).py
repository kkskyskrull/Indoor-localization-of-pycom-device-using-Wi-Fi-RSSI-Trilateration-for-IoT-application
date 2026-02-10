import machine
import time
import utime
import gc
import usocket as socket
import struct
from machine import RTC
from pytrack import Pytrack
from L76micropyGPS import L76micropyGPS
from micropyGPS import MicropyGPS
from network import WLAN

gc.enable()
time.sleep(2)

# --- Setup GPS ---
py = Pytrack()
my_gps = MicropyGPS(location_formatting='dd')
L76 = L76micropyGPS(my_gps, py)
gpsThread = L76.startGPSThread()
print("GPS thread started:", gpsThread)

# --- Setup WLAN ---
wlan = WLAN(mode=WLAN.STA)

# --- UDP connection ---
SERVER_IP = "192.168.4.1"
PORT = 5000
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

counter = 0
lat, lon, alt = 0.0, 0.0, 0.0
hdop = 0.0
speed = 0.0
course = 0.0
gps_timestamp = 0.0

while True:
    now = utime.ticks_ms()

    # --- Update GPS values ---
    if my_gps.latitude and my_gps.longitude:
        lat = my_gps.latitude[0]
        lon = my_gps.longitude[0]
        alt = my_gps.altitude if my_gps.altitude else float('nan')
        hdop = my_gps.hdop if my_gps.hdop else float('nan')
        gps_timestamp = (
            my_gps.timestamp[0] * 3600 +
            my_gps.timestamp[1] * 60 +
            my_gps.timestamp[2]
        ) if my_gps.timestamp else 0
        speed = my_gps.speed[2] if isinstance(my_gps.speed, (list, tuple)) else my_gps.speed  # kph
        course = my_gps.course if my_gps.course else float('nan')

    # --- Send payload: lat, lon, alt, hdop, timestamp, speed, course, counter, ts_client ---
    payload = struct.pack(">fffffffHI",
                        float(lat), float(lon), float(alt),
                        float(hdop), float(gps_timestamp),
                        float(speed), float(course),
                        counter,
                        now & 0xFFFFFFFF)

    s.sendto(payload, (SERVER_IP, PORT))


    counter = (counter + 1) & 0xFFFF
    utime.sleep_ms(10)  # 100 Hz sending

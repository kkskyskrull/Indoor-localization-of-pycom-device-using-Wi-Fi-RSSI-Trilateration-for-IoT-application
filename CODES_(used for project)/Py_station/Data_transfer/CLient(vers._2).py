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
rssi_cache = [0, 0, 0]

target_ssids = ["Pygate_AP", "Pygate_AP(2)", "Pygate_AP_="]
ap_channels = [1, 6, 11]  # adjust based on your APs

def get_rssi_values():
    """Fast RSSI scan on specific channels only."""
    rssis = rssi_cache[:]  # keep previous values if scan fails
    for ch in ap_channels:
        scan_results = wlan.scan(channel=ch, type=WLAN.SCAN_ACTIVE, scantime=(10,20))
        for net in scan_results:
            if net.ssid in target_ssids and net.rssi != 0:
                idx = target_ssids.index(net.ssid)
                rssis[idx] = net.rssi
    return rssis

while True:
    now = utime.ticks_ms()

    # Get GPS data
    if my_gps._latitude and my_gps._longitude:
        lat = my_gps._latitude[0] if my_gps._latitude else float('nan')
        lon = my_gps._longitude[0] if my_gps._longitude else float('nan')
        alt = my_gps.geoid_height if my_gps.geoid_height else float('nan')

    # Update RSSI
    rssi_cache = get_rssi_values()

    # Send payload
    payload = struct.pack(">fffHhhhI",
                          float(lat), float(lon), float(alt),
                          counter,
                          rssi_cache[0], rssi_cache[1], rssi_cache[2],
                          now & 0xFFFF)
    s.sendto(payload, (SERVER_IP, PORT))

    counter = (counter + 1) & 0xFFFF
    utime.sleep_ms(100)  # 10 Hz sending

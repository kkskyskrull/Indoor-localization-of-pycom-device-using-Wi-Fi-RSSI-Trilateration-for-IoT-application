import machine
import time
import utime
import gc
import usocket as socket
import struct
from machine import RTC
from pycoproc_1 import Pycoproc
from L76GNSS import L76GNSS
from network import WLAN

gc.enable()
time.sleep(2)

# --- Setup RTC ---
rtc = RTC()
rtc.ntp_sync("pool.ntp.org")
utime.sleep_ms(750)
utime.timezone(7200)
print("RTC set:", rtc.now())

# --- Setup GPS ---
py = Pycoproc(Pycoproc.PYTRACK)
l76 = L76GNSS(py, timeout=30)

# --- Setup WLAN ---
wlan = WLAN(mode=WLAN.STA)

# --- UDP connection ---
SERVER_IP = "192.168.4.1"
PORT = 5000
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

counter = 0
lat, lon = 0.0, 0.0
last_gps_update = utime.ticks_ms()
last_rssi_update = utime.ticks_ms()
rssi_cache = [0, 0, 0]

target_ssids = ["Pygate_AP", "Pygate_AP(2)", "Pygate_AP_="]
ap_channels = [1, 6, 11]  # replace with actual channels of your APs

def get_rssi_values():
    """Fast RSSI scan on specific channels only, avoid zeros for connected AP."""
    rssis = rssi_cache[:]  # start with previous values to avoid overwriting with 0
    for ch in ap_channels:
        scan_results = wlan.scan(channel=ch, type=WLAN.SCAN_ACTIVE, scantime=(10,20))
        for net in scan_results:
            ssid_str = net.ssid
            if ssid_str in target_ssids:
                idx = target_ssids.index(ssid_str)
                if net.rssi != 0:
                    rssis[idx] = net.rssi
                # If net.rssi == 0, keep previous cached value
    return rssis

while True:
    now = utime.ticks_ms()

    # Update GPS only once per second
    if utime.ticks_diff(now, last_gps_update) >= 1000:
        coord = l76.coordinates()
        lat = coord[0] if coord[0] is not None else float('nan')
        lon = coord[1] if coord[1] is not None else float('nan')
        last_gps_update = now

    # Update RSSI once per second
    #if utime.ticks_diff(now, last_rssi_update) >= 1000:
    rssi_cache = get_rssi_values()
       # last_rssi_update = now

    # Send message at 10 Hz with cached RSSI
    payload = struct.pack(">ffHhhhI",
                          lat, lon, counter,
                          rssi_cache[0], rssi_cache[1], rssi_cache[2],
                          now & 0xFFFF)
    s.sendto(payload, (SERVER_IP, PORT))

    counter = (counter + 1) & 0xFFFF
    utime.sleep_ms(100)  # 10 Hz sending

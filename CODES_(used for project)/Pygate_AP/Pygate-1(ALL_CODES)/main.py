# # ---------------------------------------------------------------- My code for connecting to pygate over wifi
from network import WLAN
import time

# Correct: set SSID and auth during object creation
ap = WLAN(mode=WLAN.AP, ssid='Pygate_AP', auth=(WLAN.WPA2, '12345678'), channel=1)

print("AP started with SSID:", ap.ssid())
print("AP IP:", ap.ifconfig())

# while True:
#     stations = ap.status("stations")  # list of (MAC, RSSI) tuples
#     for mac, rssi in stations:
#         print("Client:", mac, "RSSI:", rssi, "dBm")
#     time.sleep(2)

# # ------------------------------------------------------------------------------------------------




'''
Note:
- Turn off your warp VPN
- Edit advanced settings of your pygate network in laptop
- Turn off your network firewall in laptop
'''

from network import WLAN
import time

# Correct: set SSID and auth during object creation
ap = WLAN(mode=WLAN.AP, ssid='Pygate_AP_=', auth=(WLAN.WPA2, '12345678'))

print("AP started with SSID: Pygate_AP_=" )
print("AP IP:", ap.ifconfig())

# while True:
#     stations = ap.status("stations")  # list of (MAC, RSSI) tuples
#     for mac, rssi in stations:
#         print("Client:", mac, "RSSI:", rssi, "dBm")
#     time.sleep(2)
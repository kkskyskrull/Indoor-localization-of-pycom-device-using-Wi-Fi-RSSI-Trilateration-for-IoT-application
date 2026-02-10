# # main.py -- WiFi connect + LED status
# import pycom
# from network import WLAN
# import machine
# import time

# # Disable default heartbeat
# pycom.heartbeat(False)

# # Start Wi-Fi in station mode
# wlan = WLAN(mode=WLAN.STA)

# # Wi-Fi credentials
# SSID = 'JLV-15-19'
# PASSWORD = '0365773114'

# # Try to connect
# print("Connecting to WiFi...")
# pycom.rgbled(0xFF0000)   # Red = not connected yet
# wlan.connect(SSID, auth=(WLAN.WPA2, PASSWORD))

# # Wait until connected
# timeout = 15  # seconds
# t_start = time.time()
# while not wlan.isconnected() and (time.time() - t_start) < timeout:
#     machine.idle()

# if wlan.isconnected():
#     print("WiFi connected successfully")
#     print("Network config:", wlan.ifconfig())
#     pycom.rgbled(0x00FF00)   # Green = connected
# else:
#     print("Failed to connect to WiFi")
#     pycom.rgbled(0x0000FF)   # Blue = failed

# ------------------------------------------------------------ AP MODE CODE

from network import WLAN
import time
# Create WLAN object
wlan = WLAN()

# Initialize in Access Point mode
wlan.init(mode=WLAN.AP, ssid="fipy-wlan-e504", auth=(WLAN.WPA2, "www.pycom.io"))
                                                                
# Print AP network info (IP, netmask, gateway, DNS)
print("AP started. Network info:", wlan.ifconfig(id=1))
time.sleep(10)

# ------------------------------------------------------------------- Pygate's client code
'''
from network import WLAN
import machine
import time

# Initialize WLAN in station mode
wlan = WLAN(mode=WLAN.STA)

# SSID and Password
ssid = 'Pygate_AP'
password = '12345678'

# Connect to Wi-Fi
print("Connecting to Wi-Fi...")
wlan.connect(ssid=ssid, auth=(WLAN.WPA2, password))

# Wait until connected
timeout = 15  # seconds
start = time.time()

while not wlan.isconnected():
    if time.time() - start > timeout:
        print("Connection failed! Check SSID/Password.")
        break
        # machine.reset()  # restart if cannot connect
    time.sleep(1)

print("Connected!")
print("Network config:", wlan.ifconfig())  # (IP, subnet, gateway, DNS)

# rssi = wlan.rssi()  # sta is WLAN(mode=WLAN.STA) for client
'''

from network import WLAN
import machine
import time

# Initialize WLAN in station mode
wlan = WLAN(mode=WLAN.STA)

# SSID and Password
ssid = 'Pygate_AP(2)'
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
        machine.reset()  # restart if cannot connect
    time.sleep(1)

print("Connected!")
print("Network config:", wlan.ifconfig())  # (IP, subnet, gateway, DNS)

# rssi = wlan.rssi()  # sta is WLAN(mode=WLAN.STA) for client


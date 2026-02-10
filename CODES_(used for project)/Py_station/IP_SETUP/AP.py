from network import WLAN
import time
# Create WLAN object
wlan = WLAN()

# Initialize in Access Point mode

# For fipy 1
# wlan.init(mode=WLAN.AP, ssid="fipy-wlan-e504", auth=(WLAN.WPA2, "www.pycom.io"))

# For fipy 2
wlan.init(mode=WLAN.AP, ssid="fipy-wlan-fbf0", auth=(WLAN.WPA2, "www.pycom.io"))

                                                                
# Print AP network info (IP, netmask, gateway, DNS)
print("AP started. Network info:", wlan.ifconfig(id=1))
time.sleep(10)
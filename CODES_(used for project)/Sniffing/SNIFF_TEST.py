from network import WLAN
import ubinascii, time

# --- CONFIG ---
TARGET_MAC = '80:7d:3a:c2:e5:04'   # client device
ANTENNA = WLAN.EXT_ANT              # use WLAN.INT_ANT if no external antenna

# --- Setup ---
def macstr_to_bytes(mac):
    return ubinascii.unhexlify(mac.replace(':','').lower()) if mac else None

TARGET = macstr_to_bytes(TARGET_MAC)

def safe_get(attr, obj):
    try:
        return getattr(obj, attr)
    except:
        try:
            return obj[attr]
        except:
            return None

# Initialize Wi-Fi in STA mode and promiscuous mode
wlan = WLAN(mode=WLAN.AP,ssid="Pygate_AP(2)", antenna=ANTENNA)
wlan.promiscuous(True)

print("Sniffer started on target MAC {}".format(TARGET_MAC))

# --- Callback for packets ---
def pack_cb(arg):
    try:
        pk = wlan.wifi_packet()
        data = safe_get('data', pk)
        if not data or len(data) < 16:
            return

        # Extract source MAC
        src = bytes(data)[10:16]

        # Filter only our target MAC
        if src == TARGET:
            print(pk)
    except Exception as e:
        pass  # silent fail to avoid callback blocking

# --- Register callback for management frames ---
wlan.callback(trigger=WLAN.EVENT_PKT_MGMT, handler=pack_cb)

# --- Keep alive loop ---
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    wlan.promiscuous(False)
    wlan.callback(trigger=WLAN.EVENT_PKT_MGMT, handler=None)
    print("Sniffer stopped")

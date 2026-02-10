# tiny_minimal_sniffer.py
# Outputs CSV lines: mac,rssi,channel
from network import WLAN
import ubinascii, time, sys

# ---------- CONFIG ----------
TARGET_MAC = '80:7d:3a:c2:e5:04'   # put '' (empty string) to print all observed src MACs
CHANNEL = 6                        # single channel to listen on
ANTENNA = WLAN.EXT_ANT             # or WLAN.INT_ANT
# -----------------------------

def macstr_to_bytes(mac):
    return ubinascii.unhexlify(mac.replace(':','').lower()) if mac else None

TARGET = macstr_to_bytes(TARGET_MAC)

def mac_to_str(b):
    return ':'.join('{:02x}'.format(x) for x in b) if b else ''

wlan = WLAN(mode=WLAN.AP,ssid="Pygate-2",antenna=ANTENNA)
wlan.promiscuous(True)
try:
    wlan.channel(CHANNEL)
except:
    pass

def safe_get(attr, obj):
    try: return getattr(obj, attr)
    except: 
        try: return obj[attr]
        except: return None

def pkt_cb(arg=None):
    try:
        pk = wlan.wifi_packet()
    except:
        return
    data = safe_get('data', pk)
    rssi = safe_get('rssi', pk) or safe_get('signal', pk) or None
    ch = safe_get('channel', pk) or CHANNEL

    if not data or len(data) < 16:
        return

    b = bytes(data)
    # common 802.11 header offsets: addr1(dst)=bytes[4:10], addr2(src)=bytes[10:16]
    src = b[10:16]
    # dst = b[4:10]   # not used, but available if needed

    # if filtering, only print when src == TARGET
    if TARGET and src != TARGET:
        return

    print("{},{},{}".format(mac_to_str(src), rssi if rssi is not None else '', ch))

wlan.callback(trigger=WLAN.EVENT_PKT_ANY, handler=pkt_cb)

print("mac,rssi,channel")
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    wlan.callback(trigger=WLAN.EVENT_PKT_ANY, handler=None)
    wlan.promiscuous(False)
    sys.exit(0)

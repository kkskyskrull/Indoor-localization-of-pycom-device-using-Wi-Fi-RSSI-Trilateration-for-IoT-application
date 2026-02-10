# main.py -- put your code here!
# tiny_minimal_sniffer.py
# Outputs CSV lines: mac,rssi,channel
from network import WLAN
import ubinascii, time, sys,os

# ---------- CONFIG ----------
TARGET_MAC = '80:7d:3a:c2:e5:04'   # put '' (empty string) to print all observed src MACs
CHANNEL = 11                        # single channel to listen on
ANTENNA = WLAN.EXT_ANT             # or WLAN.INT_ANT
CSV_FILE = 'sniffer_log.txt'  # <-- file path for log
INACTIVITY_TIMEOUT = 10            # seconds of no-written-packets before exit
# -----------------------------



def macstr_to_bytes(mac):
    return ubinascii.unhexlify(mac.replace(':','').lower()) if mac else None

TARGET = macstr_to_bytes(TARGET_MAC)

def mac_to_str(b):
    return ':'.join('{:02x}'.format(x) for x in b) if b else ''

wlan = WLAN(mode=WLAN.AP,ssid="Pygate_AP(3)",antenna=ANTENNA)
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

# ---------- OPEN CSV FILE ----------
try:
    f = open(CSV_FILE, 'a')          # append mode so logs persist
    if os.stat(CSV_FILE)[6] == 0:    # file empty → write header
        f.write("mac,rssi,channel,noise,rate,sig_len\n")
        f.flush()
except Exception as e:
    print("Error opening log file:", e)
    sys.exit(1)
# ----------------------------------

# last time we successfully wrote a packet (seconds)
last_write_ts = time.time()

def pkt_cb(arg=None):
    global last_write_ts
    try:
        pk = wlan.wifi_packet()
    except:
        return
    data = safe_get('data', pk)
    rssi = safe_get('rssi', pk) or safe_get('signal', pk) or None
    ch = safe_get('channel', pk) or CHANNEL
    noise = safe_get('noise_floor', pk) or ''
    rate = safe_get('rate', pk) or ''
    sigl=safe_get('sig_len',pk)

    if not data or len(data) < 16:
        return

    b = bytes(data)
    # common 802.11 header offsets: addr1(dst)=bytes[4:10], addr2(src)=bytes[10:16]
    src = b[10:16]
    # dst = b[4:10]   # not used, but available if needed

    # if filtering, only print when src == TARGET
    if TARGET and src != TARGET:
        return

    print("{},{},{},{},{},{}".format(mac_to_str(src), rssi if rssi is not None else '', ch,noise,rate,sigl))
    line = "{},{},{},{},{},{}\n".format(mac_to_str(src), rssi, ch,noise,rate,sigl)
    try:
        f.write(line)
        f.flush()  # ensure it's written immediately
        last_write_ts = time.time()   # <-- update last successful write time
        # print(pk)
    except:
        pass

wlan.callback(trigger=WLAN.EVENT_PKT_ANY, handler=pkt_cb)

# print("mac,rssi,channel")
try:
    while True:
        time.sleep(1)
        if (time.time() - last_write_ts) >= INACTIVITY_TIMEOUT:
            print("No packets written for {} seconds — shutting down.".format(INACTIVITY_TIMEOUT))
            break
except KeyboardInterrupt:
    print("KeyboardInterrupt received — shutting down.")
finally:
    # cleanup: unregister callback, turn off promiscuous, close file
    try:
        wlan.callback(trigger=WLAN.EVENT_PKT_ANY, handler=None)
    except:
        pass
    try:
        wlan.promiscuous(False)
    except:
        pass
    try:
        f.close()
    except:
        pass
    sys.exit(0)
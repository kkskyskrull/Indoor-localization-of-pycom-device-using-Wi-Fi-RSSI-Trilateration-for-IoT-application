# fipy_pytrack_client.py
# Full FiPy client: scan RSSI, read GPS (L76), log locally, sequentially connect to multiple Pygate APs and send JSON lines.

import gc
import time
import utime
import os
import machine
import ujson as json
import usocket as socket
import network

# Hardware modules (make sure these imports match your files)
from machine import RTC
from pycoproc_1 import Pycoproc
from L76GNSS import L76GNSS

gc.collect()

# ----------------- USER CONFIG -----------------
DEVICE_ID = "pytrack_" + "".join(["%02X" % b for b in machine.unique_id()])[:12]

# List your Pygates here. If APs are open, pw=None. IP is usually 192.168.4.1 for devices in AP mode.
PYGATES = [
    {"ssid": "Pygate1", "pw": None, "ip": "192.168.4.1", "port": 5000},
    {"ssid": "Pygate2", "pw": None, "ip": "192.168.4.1", "port": 5000},
    {"ssid": "Pygate3", "pw": None, "ip": "192.168.4.1", "port": 5000},
]

LOGFILE = "/flash/gps_client_log.txt"
LOG_ROTATE_BYTES = 1024 * 1024   # rotate at ~1MB (tune as needed)

# GPS spoofing toggle: False = real GPS, True = add shift
SPOOF_GPS = False
SPOOF_SHIFT_LAT = 0.0006   # approx ~67m (adjust as needed)
SPOOF_SHIFT_LON = 0.0006

# Loop timing
CYCLE_SECONDS = 2          # time between main loop iterations
CONNECT_TIMEOUT = 8        # seconds to wait while connecting to AP or socket
SEND_TIMEOUT = 5           # seconds waiting for ACK from server
PER_GATE_RETRIES = 1       # number of retries per Pygate per cycle
# ------------------------------------------------

# ----------------- Setup WiFi (station) -----------------
wlan = network.WLAN(mode=network.WLAN.STA)
# Make sure it's enabled
if not wlan.active():
    wlan.active(True)

# ----------------- Setup RTC (NTP) -----------------
rtc = RTC()
try:
    rtc.ntp_sync("pool.ntp.org")
    utime.sleep_ms(700)
except Exception as e:
    print("NTP sync failed:", e)

# ----------------- Setup Pytrack GPS -----------------
py = Pycoproc(Pycoproc.PYTRACK)
l76 = L76GNSS(py, timeout=30)   # timeout in seconds for fix functions

# ----------------- Helpers -----------------
def rotate_log_if_needed():
    try:
        if LOGFILE in os.listdir("/flash"):
            size = os.stat(LOGFILE)[6]  # index 6 is size in bytes
        else:
            size = 0
    except Exception:
        size = 0

    if size >= LOG_ROTATE_BYTES:
        # rotate
        ts = int(utime.time())
        old = "/flash/gps_client_log_{}.txt".format(ts)
        try:
            os.rename(LOGFILE, old)
            print("Rotated log to", old)
        except Exception as e:
            print("Log rotate failed:", e)

def safe_append_log(record):
    try:
        rotate_log_if_needed()
        with open(LOGFILE, "a") as f:
            f.write(json.dumps(record) + "\n")
            f.flush()
    except Exception as e:
        print("Failed to write log:", e)

def scan_rssi(known_ssids=None):
    """Return dict of SSID -> rssi for detected APs (only those in known_ssids if provided)."""
    try:
        nets = wlan.scan()  # list of tuples (ssid, bssid, channel, rssi, authmode, hidden)
    except Exception as e:
        print("Scan failed:", e)
        return {}
    rssi_map = {}
    for net in nets:
        ssid = net[0]
        # ssid may be bytes
        if isinstance(ssid, bytes):
            ssid = ssid.decode('utf-8', 'ignore')
        rssi = net[3]
        if not known_ssids or ssid in known_ssids:
            rssi_map[ssid] = rssi
    return rssi_map

def connect_to_ap(ssid, password=None, timeout=CONNECT_TIMEOUT):
    """Connect to an AP and return True if connected."""
    try:
        # quick disconnect previous association
        try:
            wlan.disconnect()
            time.sleep(0.1)
        except Exception:
            pass

        if password:
            wlan.connect(ssid, auth=(network.WLAN.WPA2, password), timeout=timeout*1000)
        else:
            wlan.connect(ssid, timeout=timeout*1000)

        # wait for connection (poll)
        start = utime.time()
        while utime.time() - start < timeout:
            if wlan.isconnected():
                return True
            time.sleep(0.2)
        return False
    except Exception as e:
        print("connect_to_ap exception:", e)
        return False

def disconnect_ap():
    try:
        wlan.disconnect()
    except Exception:
        pass

def send_to_pygate(pygate, payload, timeout_send=SEND_TIMEOUT):
    """Connect to a Pygate AP, open TCP to pygate['ip']:port, send payload (bytes), wait for ACK, return result dict."""
    result = {"ssid": pygate["ssid"], "ip": pygate.get("ip"), "port": pygate.get("port", 5000), "ok": False, "err": None, "ack": None, "connect_time": None}
    ssid = pygate["ssid"]
    pw = pygate.get("pw")
    ip = pygate.get("ip")
    port = pygate.get("port", 5000)

    # Connect to AP
    t0 = utime.time()
    ok = connect_to_ap(ssid, pw)
    result["connect_time"] = utime.time() - t0
    if not ok:
        result["err"] = "assoc_failed"
        return result

    # create socket and connect to server IP
    s = None
    try:
        s = socket.socket()
        s.settimeout(timeout_send)
        s.connect((ip, port))
        # send (payload is a bytes object)
        s.send(payload)
        # wait for ack (small)
        try:
            ack = s.recv(256)
            result["ack"] = ack.decode() if isinstance(ack, bytes) else ack
            result["ok"] = True
        except Exception as e:
            result["err"] = "no_ack:" + str(e)
    except Exception as e:
        result["err"] = "socket_err:" + str(e)
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass
        # disconnect from AP so we can move to next Pygate
        disconnect_ap()
    return result

# ----------------- Main Loop -----------------
print("Starting FiPy client. Device ID:", DEVICE_ID)
print("Known Pygates:", [p["ssid"] for p in PYGATES])

while True:
    cycle_start = utime.time()

    # 1) scan RSSI for known Pygates
    known_ssids = [p["ssid"] for p in PYGATES]
    rssi_map = scan_rssi(known_ssids=known_ssids)

    # 2) get GPS coords (non-blocking call). Optionally wait for fix — uncomment if you want to wait.
    lat, lon = l76.coordinates()   # returns (lat, lon) or (None, None)
    # Example: wait for valid fix up to N seconds (uncomment if desired)
    # wait_for_fix = False
    # if wait_for_fix:
    #     start = utime.time()
    #     while (lat is None or lon is None) and utime.time() - start < 15:
    #         time.sleep(1)
    #         lat, lon = l76.coordinates()

    # Optionally spoof GPS for testing
    if SPOOF_GPS and lat is not None and lon is not None:
        lat_send = lat + SPOOF_SHIFT_LAT
        lon_send = lon + SPOOF_SHIFT_LON
        spoof_flag = True
    else:
        lat_send = lat
        lon_send = lon
        spoof_flag = False

    # Prepare base record & payload
    rec = {
        "device_id": DEVICE_ID,
        "timestamp": utime.time(),
        "lat_gps": lat,
        "lon_gps": lon,
        "lat_send": lat_send,
        "lon_send": lon_send,
        "spoof": spoof_flag,
        "rssi_map": rssi_map,
        "wifi_assoc_ssid": wlan.ssid() if wlan.isconnected() else None
    }

    # serialize JSON that we'll send to servers (newline terminated)
    payload_json = json.dumps({
        "device_id": DEVICE_ID,
        "timestamp": rec["timestamp"],
        "lat": rec["lat_send"],
        "lon": rec["lon_send"],
        "rssi_map": rssi_map
    }) + "\n"
    payload_bytes = payload_json.encode()

    # 3) log locally first
    safe_append_log(rec)

    # 4) sequentially send to each Pygate (connect -> send -> disconnect)
    sent_results = []
    for pyg in PYGATES:
        ok_result = {"ssid": pyg["ssid"], "attempts": []}
        for attempt in range(PER_GATE_RETRIES + 1):
            r = send_to_pygate(pyg, payload_bytes)
            ok_result["attempts"].append(r)
            if r.get("ok"):
                break
            # small backoff before retry
            time.sleep(0.3)
        sent_results.append(ok_result)

    # 5) augment record with send results and append to log (optional write)
    rec["sent_results"] = sent_results
    safe_append_log(rec)  # write another line including send metadata

    # 6) debug print
    print("Cycle done:", rec["timestamp"], "GPS:", (lat, lon), "Spoof sent:", spoof_flag)
    for sres in sent_results:
        print("->", sres["ssid"], sres["attempts"][-1])

    # 7) sleep until next cycle (respect cycle interval)
    elapsed = utime.time() - cycle_start
    to_sleep = CYCLE_SECONDS - elapsed
    if to_sleep > 0:
        time.sleep(to_sleep)

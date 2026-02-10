import machine
import time
import utime
import gc
import usocket as socket
import json
from machine import RTC
from pycoproc_1 import Pycoproc
from L76GNSS import L76GNSS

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

# --- TCP connection ---
SERVER_IP = "192.168.4.1"  # Pygate server IP
PORT = 5000

s = socket.socket()
try:
    s.connect((SERVER_IP, PORT))
    print("Connected to server", SERVER_IP)
except Exception as e:
    print("Connection failed:", e)
    raise SystemExit

# --- Main loop ---
while True:
    coord = l76.coordinates()
    # Wait for a valid GPS fix
    # while coord == (None, None):
    #     print("Waiting for GPS fix...")
    #     time.sleep(1)
    #     coord = l76.coordinates()

    gps_msg = {
        "lat": coord[0],
        "lon": coord[1],
        "timestamp": utime.time()
    }
    try:
        # send JSON + newline
        s.send((json.dumps(gps_msg) + "\n").encode())
        print("Sent GPS:", gps_msg)
        # receive ACK
        ack = s.recv(1024)
        print("Server reply:", ack.decode())
    except Exception as e:
        print("Error sending data:", e)
        break

    time.sleep(1)

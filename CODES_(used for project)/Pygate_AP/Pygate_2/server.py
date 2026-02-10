import usocket as socket
import ujson as json        # ujson is smaller/faster on MicroPython if available
import time
# assume `ap` exists and is the AP interface
from main import ap 

SERVER_IP = "192.168.4.1"     # bind all interfaces (or "192.168.4.1")
PORT = 5000
LOGFILE = "/flash/gps_log.txt"

server = socket.socket()
server.bind((SERVER_IP, PORT))
server.listen(1)
print("Listening on {}:{}".format(SERVER_IP, PORT))

while True:
    print("Waiting for a client...")
    conn, addr = server.accept()
    print("Client connected:", addr)
    buffer = ""

    # open logfile once for this client session
    try:
        f = open(LOGFILE, "a")
    except Exception as e:
        print("Could not open log file:", e)
        f = None

    try:
        while True:
            data = conn.recv(1024)       # blocks until data or socket closed
            if not data:
                print("No data received — client likely disconnected.")
                break                   # client closed connection -> break to accept loop

            buffer += data.decode()      # accumulate and handle fragmentation
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                if not line:
                    continue
                try:
                    gps_data = json.loads(line)
                    # add a server timestamp if you want:
                    gps_data["Wifi_details(RSSI)"] = ap.ap_sta_list()
                    print("Received:", gps_data)
                    if f:
                        f.write(json.dumps(gps_data) + "\n")
                        f.flush()
                    conn.send(b"ACK\n")
                except Exception as je:
                    print("JSON error for line:", je)
    except Exception as sock_e:
        print("Socket error:", sock_e)
    finally:
        try:
            conn.close()
        except:
            pass
        if f:
            f.close()
        print("Client handler finished, back to accept()")

import usocket as socket
import struct
import utime

SERVER_IP = "0.0.0.0"  # Listen on all interfaces
PORT = 5000
LOG_FILE = "udp_log.txt"

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind((SERVER_IP, PORT))

print("UDP server listening on {}:{}".format(SERVER_IP, PORT))

with open(LOG_FILE, "a") as f:  # open log file in append mode
    while True:
        try:
            data, addr = s.recvfrom(1024)  # buffer size
            # Unpack binary data: lat, lon, counter, rssi1, rssi2, rssi3, ts_client
            lat, lon, counter, rssi1, rssi2, rssi3, ts_client = struct.unpack(">ffHhhhI", data)
            ts_server = utime.ticks_ms() & 0xFFFF

            log_line = "From {}: lat={}, lon={}, counter={}, rssi1={}, rssi2={}, rssi3={}, ts_client={}, ts_server={}\n".format(
                addr, lat, lon, counter, rssi1, rssi2, rssi3, ts_client, ts_server
            )

            print(log_line.strip())  # optional: print to console
            f.write(log_line)
            f.flush()  # ensure it's written immediately

        except Exception as e:
            print("Error:", e)

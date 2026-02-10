import usocket as socket
import struct
import utime

# new change
import gc
gc.enable()

SERVER_IP = "0.0.0.0"  # listen on all interfaces
PORT = 5000
LOG_FILE = "rssi_log.txt"

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((SERVER_IP, PORT))

print("UDP server listening on {}:{}".format(SERVER_IP, PORT))

with open(LOG_FILE, "a") as f:
    while True:
        try:
            data, addr = sock.recvfrom(1024)  # buffer size
            # Unpack: lat, lon, alt, counter, rssi1, rssi2, rssi3, ts_client
            lat, lon, alt, counter, rssi1, rssi2, rssi3, ts_client = struct.unpack(">fffHhhhI", data)
            ts_server = utime.ticks_ms() & 0xFFFF
            rssi1_alt=ap.ap_sta_list()[0][1]
            log_line = "From {}: lat={}, lon={}, alt={} m, counter={}, rssi1={},rss1(alt.)={},rssi2={}, rssi3={}, ts_client={}, ts_server={}\n".format(
                addr, lat, lon, alt, counter, rssi1,rssi1_alt,rssi2, rssi3, ts_client, ts_server
            )
            #new change
            
            print(log_line.strip())
            f.write(log_line)
            f.flush()

        except Exception as e:
            print("Error:", e)

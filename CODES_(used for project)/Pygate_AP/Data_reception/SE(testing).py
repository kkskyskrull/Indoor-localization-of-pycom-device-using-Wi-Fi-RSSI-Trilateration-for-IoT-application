import usocket as socket
import struct
import utime
import gc

gc.enable()

SERVER_IP = "0.0.0.0"
PORT = 5000
LOG_FILE = "rssi1.txt"

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((SERVER_IP, PORT))

print("UDP server listening on {}:{}".format(SERVER_IP, PORT))

with open(LOG_FILE, "a") as f:
    while True:
        try:
            data, addr = sock.recvfrom(1024)

            # Unpack according to new structure:
            # lat, lon, alt, hdop, gps_timestamp, speed, course, counter, ts_client
            lat, lon, alt, hdop, gps_timestamp, speed, course, counter, ts_client = struct.unpack(">fffffffHI", data)
            ts_server = utime.ticks_ms() & 0xFFFFFFFF
            rssi1=ap.ap_sta_list()[0][1]
            log_line = (
                "From {}: lat={:.6f}, lon={:.6f}, alt={:.2f} m, "
                "hdop={:.2f}, gps_time={:.2f}s, speed={:.2f} kph, "
                "course={:.2f}°, counter={}, ts_client={}, ts_server={},rssi1={}\n"
            ).format(
                addr, lat, lon, alt, hdop, gps_timestamp,
                speed, course, counter, ts_client, ts_server,rssi1
            )

            print("Free Mem: {}".format(gc.mem_free()))
            print(log_line.strip())

            f.write(log_line)
            f.flush()

        except Exception as e:
            print("Error:", e)

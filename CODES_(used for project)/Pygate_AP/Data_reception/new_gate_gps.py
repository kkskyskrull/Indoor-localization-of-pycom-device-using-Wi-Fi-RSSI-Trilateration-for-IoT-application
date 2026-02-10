import usocket as socket
import json

print(ap.ap_sta_list())

SERVER_IP = "192.168.4.1"  # Pygate IP
PORT = 5000

server_socket = socket.socket()
server_socket.bind((SERVER_IP, PORT))
server_socket.listen(2)
print("Server listening on {}:{}".format(SERVER_IP, PORT))

conn, addr = server_socket.accept()
print("Client connected:", addr)

buffer = ""

while True:
    try:
        data = conn.recv(1024)
        if not data:
            continue  # no data yet

        buffer += data.decode()
        while "\n" in buffer:
            line, buffer = buffer.split("\n", 1)
            try:
                gps_data = json.loads(line)
                print("Received GPS:", gps_data)
                print(ap.ap_sta_list())
                conn.send(b"ACK\n")
            except Exception as e:
                print("JSON decode error:", e)
    except Exception as e:
        print("Socket error:", e)
        break

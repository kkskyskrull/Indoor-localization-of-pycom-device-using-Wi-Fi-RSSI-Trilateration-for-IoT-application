import csv
import re

# Input and output file names
input_file = "14_LOC/RSSI.txt"
output_file = "rssi.csv"

# Regular expression pattern to extract values
pattern = re.compile(
    r"From\s+\('([\d\.]+)',\s*(\d+)\):\s*lat=([\d\.]+),\s*lon=([\d\.]+),\s*alt=([\w\.]+)\s*m,"
    r"\s*counter=(\d+),\s*rssi1=(-?\d+),rss1\(alt.\)=(-?\d+),rssi2=(-?\d+),\s*rssi3=(-?\d+),"
    r"\s*ts_client=(\d+),\s*ts_server=(\d+)"
)

# List to hold parsed data
data = []

# Read and parse each line
with open(input_file, "r") as f:
    for line in f:
        match = pattern.search(line)
        if match:
            ip, port, lat, lon, alt, counter, rssi1, rssi1_alt, rssi2, rssi3, ts_client, ts_server = match.groups()
            data.append({
                "IP": ip,
                "Port": port,
                "Latitude": lat,
                "Longitude": lon,
                "Altitude": alt,
                "Counter": counter,
                "RSSI1": rssi1,
                "RSSI1_Alt": rssi1_alt,
                "RSSI2": rssi2,
                "RSSI3": rssi3,
                "TS_Client": ts_client,
                "TS_Server": ts_server
            })

# Write parsed data to CSV
with open(output_file, "w", newline="") as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=data[0].keys())
    writer.writeheader()
    writer.writerows(data)

print(f"✅ Parsed data successfully written to {output_file}")

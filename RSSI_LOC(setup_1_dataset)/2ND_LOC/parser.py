import csv

# Input and output file paths
input_file = '32(real one).txt'   # or 'sniffer_log.txt'
output_file = 'sniffer_log-32.csv'  # or 'sniffer_log.csv'

# Open input text file for reading
with open(input_file, 'r') as infile:
    lines = [line.strip() for line in infile if line.strip()]

# Split lines into columns
data = [line.split(',') for line in lines]

# Write to CSV file
with open(output_file, 'w', newline='') as outfile:
    writer = csv.writer(outfile)
    writer.writerows(data)

print("Converted", input_file, "→", output_file)

import serial
import time
import csv
import msvcrt

# 🔹 Change COM port if needed
ser = serial.Serial('COM9', 9600)
time.sleep(2)

file = open('data/data.csv', 'w', newline='')
writer = csv.writer(file)

writer.writerow(['timestamp', 'distance', 'label'])

label = 0

print("\n🎮 CONTROLS:")
print("Press 0 → STATIC")
print("Press 1 → APPROACHING")
print("Press 2 → MOVING AWAY")
print("Press q → Quit\n")

try:
    while True:
        # Read sensor
        line = ser.readline().decode().strip()

        try:
            distance = float(line)
            timestamp = time.time()

            print(f"{distance:.2f} cm | label: {label}")

            writer.writerow([timestamp, distance, label])

        except:
            pass

        # Keyboard control
        if msvcrt.kbhit():
            key = msvcrt.getch().decode()

            if key == '0':
                label = 0
                print("🔹 Mode: STATIC")

            elif key == '1':
                label = 1
                print("🔹 Mode: APPROACHING")

            elif key == '2':
                label = 2
                print("🔹 Mode: MOVING AWAY")

            elif key == 'q':
                print("Stopping...")
                break

except KeyboardInterrupt:
    pass

file.close()
ser.close()
import serial
import time
import pickle
import numpy as np
from collections import deque, Counter

model = pickle.load(open('model/model.pkl', 'rb'))

ser = serial.Serial('COM9', 9600)  # change if needed
ser.timeout = 0.1
time.sleep(2)

window = deque(maxlen=20)
pred_history = deque(maxlen=7)

labels = ["STATIC", "APPROACHING", "MOVING AWAY"]

print("🚀 AI System Running...\n")

while True:
    try:
        line = ser.readline().decode().strip()
        if not line:
            continue

        distance = float(line)
        timestamp = time.time()

        # Ignore invalid values
        if distance > 300 or distance < 2:
            continue

        window.append((distance, timestamp))

        if len(window) == 20:
            values = np.array([x[0] for x in window])
            times = np.array([x[1] for x in window])

            # -------- Improved Speed --------
            time_diffs = np.diff(times)
            distance_diffs = np.diff(values)
            velocities = distance_diffs / (time_diffs + 1e-6)

            velocity = np.mean(velocities[-3:])

            if abs(velocity) < 1:
                velocity = 0

            if np.std(values) < 1:
                velocity = 0

            avg_velocity = np.mean(velocities)
            acceleration = np.mean(np.diff(velocities))

            # -------- Features --------
            mean = np.mean(values)
            std = np.std(values)
            slope = (values[-1] - values[0]) / len(values)
            range_val = np.max(values) - np.min(values)
            trend_strength = np.sum(np.diff(values))
            smoothness = np.std(np.diff(values))
            direction_changes = np.sum(np.diff(np.sign(np.diff(values))) != 0)
            speed_variation = np.std(velocities)

            features = [[
                mean, std, slope, velocity,
                avg_velocity, acceleration,
                range_val, trend_strength,
                smoothness, direction_changes,
                speed_variation
            ]]

            pred = model.predict(features)[0]

            # -------- Prediction smoothing --------
            pred_history.append(pred)
            most_common = Counter(pred_history).most_common(1)[0]
            final_pred = most_common[0]
            confidence = most_common[1] / len(pred_history)

            # -------- Direction correction --------
            if velocity == 0:
                final_pred = 0
            elif velocity < -1:
                final_pred = 1
            elif velocity > 1:
                final_pred = 2

            print(f"{distance:.2f} cm | Speed: {velocity:.2f} → {labels[final_pred]} ({confidence:.2f})")

    except:
        pass
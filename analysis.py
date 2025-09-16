#!/usr/bin/env python3
import rosbag
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import cv2
from cv_bridge import CvBridge

bag_file = '2025-09-16-20-35-01.bag'
output_folder = 'analysis_run6'

import os
os.makedirs(output_folder, exist_ok=True)

gps_topic = '/mavros/global_position/global'
imu_topic = '/mavros/imu/data'

bridge = CvBridge()

bag = rosbag.Bag(bag_file)

gps_data = []
imu_data = []
# camera_msgs = []

for topic, msg, t in bag.read_messages():
    if topic == gps_topic:
        gps_data.append({'time': t.to_sec(),
                         'lat': msg.latitude,
                         'lon': msg.longitude,
                         'alt': msg.altitude})
    elif topic == imu_topic:
        imu_data.append({'time': t.to_sec(),
                         'acc_x': msg.linear_acceleration.x,
                         'acc_y': msg.linear_acceleration.y,
                         'acc_z': msg.linear_acceleration.z})

bag.close()
gps_df = pd.DataFrame(gps_data)

R = 6371000  # Earth radius in meters
lat0 = gps_df.lat.iloc[0]
lon0 = gps_df.lon.iloc[0]
gps_df['x'] = (np.radians(gps_df.lon - lon0)) * R * np.cos(np.radians(lat0))
gps_df['y'] = (np.radians(gps_df.lat - lat0)) * R
gps_df['alt'] = gps_df.alt

x = gps_df['x'].to_numpy(dtype=float)
y = gps_df['y'].to_numpy(dtype=float)

plt.figure(figsize=(6,6))
plt.plot(x, y, marker='o')
plt.xlabel('X position (m)')
plt.ylabel('Y position (m)')
plt.title('Drone 2D Trajectory')
plt.grid(True)
plt.savefig(os.path.join(output_folder, 'trajectory.png'))
plt.close()

time = gps_df['time'].to_numpy(dtype=float)
alt = gps_df['alt'].to_numpy(dtype=float)

plt.figure(figsize=(8,4))
plt.plot(time - time[0], alt)
plt.xlabel('Time (s)')
plt.ylabel('Altitude (m)')
plt.title('Altitude vs Time')
plt.grid(True)
plt.savefig(os.path.join(output_folder, 'altitude.png'))
plt.close()


start_idx = int(len(gps_df) * 0.2)
end_idx = int(len(gps_df) * 0.8)

dx = np.diff(gps_df['x'].iloc[start_idx:end_idx])
dy = np.diff(gps_df['y'].iloc[start_idx:end_idx])
dt = np.diff(gps_df['time'].iloc[start_idx:end_idx])

speeds = np.sqrt(dx**2 + dy**2) / dt
avg_speed = np.mean(speeds)
print(f'Average speed during square pattern: {avg_speed:.2f} m/s')
# Drone Square Mission Test Results

Three test flights were conducted with different combinations of **flight speed** and **takeoff altitude**, keeping the square side lengths constant:

| Test | Target Speed (m/s) | Takeoff Altitude (m) | Average Flight Velocity (m/s) |
|------|------------------|-------------------|-------------------------------|
| 1    | 2                | 5                 | 1.34                          |
| 2    | 4                | 2                 | 1.41                          |
| 3    | 1                | 7                 | 0.91                          |

## Observations

1. **Position Precision:**  
   - The drone’s ability to reach the exact corners of the square and maintain altitude decreased as the target velocity increased.  
   - Test 3 (speed = 1 m/s) showed the **highest positional precision**, while Test 2 (speed = 4 m/s) had the lowest.  
   - This behavior is expected when using a **velocity-based controller**, as higher speeds amplify small errors in position control.

   The 2D trajectories (X vs Y) for all three tests are shown below:

    | Test 1 | Test 2 | Test 3 |
    |--------|--------|--------|
    | ![Trajectory Test 1](analysis_run1/trajectory.png) | ![Trajectory Test 2](analysis_run2/trajectory.png) | ![Trajectory Test 3](analysis_run3/trajectory.png) |


2. **Altitude Trend:**  
   - All flights exhibited a slight **increase in altitude over the course of the square path**, even though the target altitude was constant.  
   - This could be due to cumulative errors in the vertical velocity controller or slight sensor drift in the simulation.

   The altitude profiles during the three tests:

    | Test 1 | Test 2 | Test 3 |
    |--------|--------|--------|
    | ![Altitude Test 1](analysis_run1/altitude.png) | ![Altitude Test 2](analysis_run2/altitude.png) | ![Altitude Test 3](analysis_run3/altitude.png) |

3. **Average Velocity:**  
   - The final average velocities are lower than the target velocities because the **takeoff and landing phases use fixed vertical velocities**, which reduce the horizontal component.  
   - Additionally, the drone briefly stops at each corner to improve positional accuracy, further decreasing the average velocity.  
   - As a result, even though the commanded speeds varied, the average velocity does not scale linearly with target speed.

## Conclusion

- Using a velocity-based offboard controller allows flexible speed commands, but **higher speeds reduce positional accuracy** in both horizontal and vertical directions.  
- Careful tuning of the velocity controller and consideration of takeoff/landing phases are important to improve overall trajectory accuracy.  
- The small increase in altitude observed in all flights may indicate the need for further **vertical control calibration** in the simulation environment.




# Environment Setup and Running the Code

1. **Launch PX4 SITL with Gazebo**  
   Open a terminal and navigate to your PX4 firmware directory, then run:

   ```bash
   make px4_sitl_default gazebo
   ```
   This code will work for Gazebo classic (Gazebo <= 11)
2. **Start MAVROS**  
   In a separate terminal, launch MAVROS using a different UDP port to avoid conflicts with your mission planner:

   ```bash
   roslaunch mavros px4.launch fcu_url:="udp://:14540@127.0.0.1:14557"
   ```
   This ensures MAVROS communicates properly with PX4 without interfering with the planner connection on port 14550.
3. **Run the Mission Planner**  
   In another terminal, run your Python (Python 3.10 was used) mission script with the desired parameters:

   ```bash
   python3 planner_vel_offboard.py --altitude <ALTITUDE> --side <SIDE_LENGTH> --speed <SPEED>
   ```
   Example:
   ```bash
   python3 planner_vel_offboard.py --altitude 5 --side 10 --speed 2
   ```
4. **Run the mission planner**   
   In another terminal, run your Python mission script with the desired parameters:

    ```bash
    python3 planner_vel_offboard.py --altitude <ALTITUDE> --side <SIDE_LENGTH> --speed <SPEED>
    ```

    Example:

    ```bash
    python3 planner_vel_offboard.py --altitude 5 --side 10 --speed 2
    ```

    - `--altitude` : Takeoff altitude in meters  
    - `--side` : Side length of the square in meters  
    - `--speed` : Desired flight speed in m/s

5. **Record Flight Data with ROSBAG**  

    While the mission is running, you can record the relevant ROS topics:

    ```bash
    rosbag record /mavros/global_position/global /mavros/imu/data
    ```

    Adjust topic names according to your simulation setup.

6. **Analyze the Flight Data**

    After completing the flight(s), process the recorded data using your analyzer script:

    ```bash
    python3 analysis.py
    ```

    This will generate plots of the drone trajectory, altitude over time, average velocity calculations, and save an image from the first corner of the square path.

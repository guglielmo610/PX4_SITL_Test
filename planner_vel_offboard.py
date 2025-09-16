#!/usr/bin/env python3
import asyncio
import argparse
import numpy as np
from mavsdk import System
from mavsdk.offboard import Offboard, VelocityNedYaw, OffboardError, PositionNedYaw
from mavsdk.camera import CameraError, Mode
import logging

logging.basicConfig(level=logging.INFO)

async def capture_camera(drone):
    """Take a single photo at the current drone position."""
    try:
        await drone.camera.set_mode(component_id=1, mode=Mode.PHOTO)
        await asyncio.sleep(2)
        await drone.camera.take_photo(component_id=1)
        print("Photo taken!")
    except CameraError as e:
        print(f"Camera capture failed: {e}")

async def run(args):
    drone = System()
    await drone.connect(system_address="udp://:14550")
    print("Waiting for drone to connect...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print("-- Connected to drone!")
            break

    print("Waiting for global position estimate...")
    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            print("-- Global position estimate OK")
            break

    print("-- Arming")
    await drone.action.arm()
    await asyncio.sleep(3)
    altitude = args.altitude
    print(f"-- Taking off to {altitude} m")
    await drone.offboard.set_velocity_ned(VelocityNedYaw(0, 0, 0, 0))
    try:
        await drone.offboard.start()
    except OffboardError as error:
        print(f"Starting offboard failed: {error._result.result}")
        await drone.action.disarm()
        return

    # Ascend to takeoff altitude
    print("-- Ascending")
    await drone.offboard.set_position_ned(PositionNedYaw(0.0, 0.0, -args.altitude, 0.0))
    await asyncio.sleep(5)

    # Define square corners
    side = args.side
    corners = [
        (0.0, 0.0),
        (0.0, side),
        (side, side),
        (side, 0.0),
        (0.0, 0.0)
    ]

    print("-- Starting square pattern")
    for i, (north_target, east_target) in enumerate(corners[1:], start=1):
        print(f"-- Moving to corner {i}: N={north_target} m, E={east_target} m")

        async for pos in drone.telemetry.position_velocity_ned():
            current_north = pos.position.north_m
            current_east = pos.position.east_m
            break

        vec_n = north_target - current_north
        vec_e = east_target - current_east
        distance = np.sqrt(vec_n**2 + vec_e**2)
        dir_n = vec_n / distance
        dir_e = vec_e / distance

        travel_time = distance / args.speed
        start_time = asyncio.get_event_loop().time()
        while asyncio.get_event_loop().time() - start_time < travel_time:
            await drone.offboard.set_velocity_ned(
                VelocityNedYaw(dir_n * args.speed, dir_e * args.speed, 0.0, 0.0)
            )
            await asyncio.sleep(0.1)

        # Stop at corner
        await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, 0.0, 0.0))
        await asyncio.sleep(1)

        if i == 1:
            await capture_camera(drone)

    # Return to start (already included in last corner)
    print("-- Square pattern completed")

    try:
        await drone.offboard.stop()
    except OffboardError as error:
        print(f"Stopping offboard failed: {error._result.result}")

    print("-- Landing")
    await drone.action.land()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PX4 Square Mission using Velocity Commands")
    parser.add_argument("--altitude", type=float, default=7.0, help="Takeoff altitude in meters")
    parser.add_argument("--side", type=float, default=10.0, help="Square side length in meters")
    parser.add_argument("--speed", type=float, default=1.0, help="Flight speed in m/s")
    args = parser.parse_args()

    asyncio.run(run(args))

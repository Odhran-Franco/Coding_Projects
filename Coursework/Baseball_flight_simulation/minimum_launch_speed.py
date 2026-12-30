# Finds the slowest launch speed that lands the ball in the same spot

import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar
from baseball_flight import baseball_flight


def minimum_launch_speed(vi, theta, omega_mag, wind):
    """
    Finds the minimum launch speed that lands the ball in the same spot as the
    original ball by changing the launch angle. Plots both flights.
    """
    spin = np.array([omega_mag, 0., 0.]) # back/top-spin only
    wind_vector = np.array([0., wind, 0.]) # head/tailwind only

    # equations of motion with this ball's spin and wind
    def equations(t, state):
        return baseball_flight(t, state, wind=wind_vector, omega=spin)

    # event for the ball hitting the ground
    def hits_ground(t, state):
        return state[2] # height above ground
    hits_ground.terminal = True # stop solver when ground is hit
    hits_ground.direction = -1 # only counts it on the way down (ignores any upward crossing)

    # flies one ball until it hits the ground
    def flight(speed, angle):
        angle_rad = np.radians(angle) # launch angle in radians
        initial_state = np.array([0., 0., 1., 0., speed * np.cos(angle_rad), speed * np.sin(angle_rad)]) # starting x, y, z, vx, vy, vz
        return solve_ivp(equations, (0, 100), initial_state, events=hits_ground,
                         rtol=1e-6, atol=1e-6) # same tolerances as Task 1

    # forward distance where the ball lands
    def landing_y(speed, angle):
        return flight(speed, angle).y_events[0][0][1]

    target = landing_y(vi, theta) # distance where the original ball lands

    # speed needed at this launch angle to land at the same distance
    def speed_needed(angle):
        # how far past or before the target the ball lands
        def miss_distance(speed):
            return landing_y(speed, angle) - target # zero when the ball lands on the target
        high = 2 * vi + 10 # upper speed limit for brentq
        while miss_distance(high) < 0: # if the ball still falls short, doubles the upper limit
            high *= 2
            if high > 1e4: # edge case 1: if no speed can reach the target, returns infinity (angle never picked)
                return np.inf
        if miss_distance(0.1) > 0: # edge case 2: if even 0.1 m/s goes past the target, returns 0.1
            return 0.1
        return brentq(miss_distance, 0.1, high) # speed between 0.1 m/s and the upper limit that lands on the target

    # rough grid of angles first, then narrows down
    angles = np.arange(1.0, 90.0, 4.0) # angles to try in degrees
    speeds = np.array([speed_needed(angle) for angle in angles]) # speed needed at each angle

    best = int(np.argmin(speeds)) # index of the best grid angle
    angle_low = angles[max(best - 1, 0)] # grid angle below the best
    angle_high = angles[min(best + 1, len(angles) - 1)] # grid angle above the best

    result = minimize_scalar(speed_needed, bounds=(angle_low, angle_high), method="bounded") # zooms in between those two angles to find the best angle (lowest speed needed)
    best_angle = result.x # best launch angle
    v_min = result.fun # minimum speed, at the best angle

    # plots the original and minimum speed flights
    fig, ax = plt.subplots()
    runs = ((vi, theta, f"original: v = {vi} m/s, theta = {theta} deg"),
            (v_min, best_angle, f"minimum: v = {v_min:.3f} m/s, theta = {best_angle:.2f} deg"))
    for speed, angle, label in runs:
        solution = flight(speed, angle)
        states = solution.y # states at each stage of flight
        ax.plot(np.sqrt(states[0]**2 + states[1]**2), states[2], label=label)
    ax.set_xlabel("ground displacement [m]")
    ax.set_ylabel("height [m]")
    ax.legend(fontsize=10)
    plt.show()

    return v_min


def main():
    speed = minimum_launch_speed(vi=45, theta=20, omega_mag=30, wind=0)
    print(f"Minimum launch speed: {speed:.2f} m/s")


if __name__ == "__main__":
    main()

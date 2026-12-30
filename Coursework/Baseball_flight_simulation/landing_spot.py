# Finds where a batted ball lands: on the field, against the wall or in the seats

import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
from baseball_flight import baseball_flight


def find_landing_spot(vi, theta, omega, wind):
    """
    Simulates one batted ball and finds where it lands (field, wall or seats).
    Plots the flight and returns the time of flight and landing distance.
    """
    spin = np.array(omega, dtype=float) # spin as numpy array
    wind = np.array(wind, dtype=float) # wind as numpy array
    theta_rad = np.radians(theta) # launch angle in radians
    initial_state = np.array([0., 0., 1., 0., vi * np.cos(theta_rad), vi * np.sin(theta_rad)]) # starting x, y, z, vx, vy, vz

    wall_distance = 115.0 # distance to wall in m
    wall_height = 3.0 # wall height in m
    seat_gradient = np.tan(np.radians(14.0)) # slope of seats behind wall
    t_max = 100.0 # time limit to solve in s, factor of safety

    # equations of motion with this ball's spin and wind
    def equations(t, state):
        return baseball_flight(t, state, wind=wind, omega=spin)

    # distance along the ground from home plate
    def horizontal_distance(state):
        return np.sqrt(state[0]**2 + state[1]**2)

    # events, solver stops when these hit zero
    # event for the ball hitting the ground
    def hits_ground(t, state):
        return state[2] # height above ground
    hits_ground.terminal = True # stop solver when ground is hit
    hits_ground.direction = -1 # only counts it on the way down (ignores any upward crossing)

    # event for the ball reaching the wall
    def reaches_wall(t, state):
        return horizontal_distance(state) - wall_distance # distance past wall
    reaches_wall.terminal = True # stop solver when wall is hit
    reaches_wall.direction = 1 # only counts it going outwards (ignores a ball curving back in)

    # event for the ball hitting the seats
    def hits_seats(t, state):
        seat_height = wall_height + (horizontal_distance(state) - wall_distance) * seat_gradient # height of the seats under the ball
        return state[2] - seat_height # height above seats
    hits_seats.terminal = True # stop solver when seats are hit
    hits_seats.direction = -1 # only counts it on the way down (ignores any upward crossing)

    # fly until ground or wall is hit
    solution = solve_ivp(equations, (0, t_max), initial_state,
                         events=(hits_ground, reaches_wall), rtol=1e-6, atol=1e-6) # default RK45 solver, tolerances 100x tighter than the accuracy needed
    times = solution.t # times at each stage of flight
    states = solution.y # states at each stage of flight

    ground_times = solution.t_events[0] # time when ground is hit (empty if none)
    wall_times = solution.t_events[1] # time when wall is hit (empty if none)

    if len(wall_times) > 0: # checks if wall was reached before landing
        wall_time = wall_times[0]
        state_at_wall = solution.y_events[1][0]
        if state_at_wall[2] <= wall_height: # too low, so it hits the wall
            landing_time = wall_time
            landing_state = state_at_wall
        else: # clears the wall, so carries on until the seats are hit
            solution2 = solve_ivp(equations, (wall_time, t_max), state_at_wall,
                                  events=hits_seats, rtol=1e-6, atol=1e-6)
            times = np.concatenate((times, solution2.t)) # adds on the second part of the flight
            states = np.concatenate((states, solution2.y), axis=1)
            landing_time = solution2.t_events[0][0]
            landing_state = solution2.y_events[0][0]
    else: # lands on ground
        landing_time = ground_times[0]
        landing_state = solution.y_events[0][0]

    landing_distance = horizontal_distance(landing_state) # distance from home plate when it lands

    # plot (solver already stops at landing)
    ground_distance = horizontal_distance(states)
    height = states[2]

    fig, ax = plt.subplots()
    ax.plot(ground_distance, height)
    ax.set_xlabel("ground displacement [m]")
    ax.set_ylabel("height [m]")
    ax.set_title(f"v = {vi} m/s, theta = {theta} deg")
    plt.show()

    return float(landing_time), float(landing_distance)


def main():
    time_of_flight, distance = find_landing_spot(vi=45, theta=30, omega=(30, 0, 0), wind=(0, 0, 0))
    print(f"Time of flight: {time_of_flight:.2f} s")
    print(f"Landing distance: {distance:.1f} m")


if __name__ == "__main__":
    main()

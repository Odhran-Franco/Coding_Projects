# Estimates the chance of a ball travelling a certain distance (Monte Carlo)

import numpy as np
from scipy.integrate import solve_ivp
from baseball_flight import baseball_flight


def distance_probability(vi_mean, vi_std, theta_mean, theta_std, wind_mean, wind_std, distance, tolerance):
    """
    Simulates lots of random balls and returns the fraction that travel at
    least the threshold distance, to within the given uncertainty.
    """
    # flies one ball and returns how far from home plate it lands
    def landing_distance(vi, theta, spin_x, wind_y):
        theta_rad = np.radians(theta) # launch angle in radians
        initial_state = np.array([0., 0., 1., 0., vi * np.cos(theta_rad), vi * np.sin(theta_rad)]) # starting x, y, z, vx, vy, vz
        spin = np.array([spin_x, 0., 0.]) # back/top-spin only
        wind = np.array([0., wind_y, 0.]) # head/tailwind only

        # equations of motion with this ball's spin and wind
        def equations(t, state):
            return baseball_flight(t, state, wind=wind, omega=spin)

        # event for the ball hitting the ground
        def hits_ground(t, state):
            return state[2] # height above ground
        hits_ground.terminal = True # stop solver when ground is hit
        hits_ground.direction = -1 # only counts it on the way down (ignores any upward crossing)

        solution = solve_ivp(equations, (0, 100), initial_state, events=hits_ground,
                             rtol=1e-6, atol=1e-6) # same tolerances as Task 1
        landing_state = solution.y_events[0][0] # state when the ball lands
        return np.sqrt(landing_state[0]**2 + landing_state[1]**2)

    n_needed = int(np.ceil(1.0 / tolerance**2)) # detections needed for N^(-1/2) <= tolerance
    max_balls = 24000 # safety limit so a test can't run forever

    rng = np.random.default_rng(12345) # fixed seed, same result every run
    n_total = 0 # number of balls simulated
    n_hit = 0 # number of balls past the threshold
    batch = 200 # number of balls drawn at a time

    while n_hit < n_needed and n_total < max_balls: # keeps going until there are enough detections
        vi = rng.normal(vi_mean, vi_std, batch) # random speeds
        theta = rng.normal(theta_mean, theta_std, batch) # random angles
        spin_x = rng.normal(3.0 * (theta - 30.0), 8.0) # random spins, mean 3(theta - 30)
        wind = rng.normal(wind_mean, wind_std, batch) # random winds

        for i in range(batch):
            n_total += 1
            # if the ball goes far enough, counts it (skips negative speeds)
            if vi[i] > 0 and landing_distance(vi[i], theta[i], spin_x[i], wind[i]) >= distance:
                n_hit += 1
                if n_hit >= n_needed:
                    break

    # if the safety limit stopped it early, the uncertainty is bigger than asked for
    if n_hit < n_needed:
        print(f"Warning: only {n_hit} of the {n_needed} detections needed after {n_total} balls, "
              f"so the uncertainty is bigger than {tolerance}")

    return n_hit / n_total # fraction of balls past the threshold


def main():
    fraction = distance_probability(vi_mean=40, vi_std=4, theta_mean=30, theta_std=8,
                                    wind_mean=0, wind_std=2, distance=100, tolerance=0.05)
    print(f"Fraction of balls that travel at least 100 m: {fraction:.3f}")


if __name__ == "__main__":
    main()

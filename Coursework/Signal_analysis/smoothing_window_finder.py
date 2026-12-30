# Works out which smoothing window was used on a signal, and its settings
#
# The original signal is known, so this tries every window until one matches.

import os
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.signal import windows, convolve


def find_smoothing_window(filename):
    """
    Tries every kernel and window size, and returns the name and parameters
    of the one that best matches the data.
    """
    convolved_signal = np.loadtxt(filename)

    original = np.repeat([0., 1., 0., 1., 0.], 200) # original signal

    # how far off a trial window is from the data, 0 is a perfect match
    def cost(window):
        model = convolve(original, window, mode="same") # convolves the original with the trial window
        return np.sum((model - convolved_signal)**2)

    best_cost = np.inf # cost of the best match so far
    best_name = None # kernel name of the best match
    best_params = None # parameters of the best match

    for window_size in range(50, 201): # tries every window size
        for name, window_func in (("flattop", windows.flattop), ("triang", windows.triang)): # kernels that only need a size
            trial_cost = cost(window_func(window_size))
            if trial_cost < best_cost:
                best_cost, best_name, best_params = trial_cost, name, (window_size,)

        for name, window_func in (("gaussian", windows.gaussian), ("kaiser", windows.kaiser)): # kernels with an extra parameter
            if name == "gaussian":
                grid = np.logspace(-1, 3, 60) # rough grid of std values
            else:
                grid = np.linspace(0.0, 60.0, 61) # rough grid of beta values

            grid_costs = [cost(window_func(window_size, value)) for value in grid] # cost at each grid point
            best_index = int(np.argmin(grid_costs)) # index of the best grid point
            low = grid[max(best_index - 1, 0)] # grid point below the best
            high = grid[min(best_index + 1, len(grid) - 1)] # grid point above the best

            # cost for this window size as a function of the extra parameter
            def cost_extra(value):
                return cost(window_func(window_size, value))
            result = minimize_scalar(cost_extra, bounds=(low, high), method="bounded") # zooms in between those two grid points

            if result.fun < grid_costs[best_index]: # keeps whichever of the grid and zoomed-in value is better
                trial_cost, extra_param = result.fun, result.x
            else:
                trial_cost, extra_param = grid_costs[best_index], grid[best_index]

            if trial_cost < best_cost:
                best_cost, best_name, best_params = trial_cost, name, (window_size, float(extra_param))

    return best_name, best_params # kernel name and parameters


def main():
    folder = os.path.dirname(os.path.abspath(__file__))
    name, parameters = find_smoothing_window(os.path.join(folder, "example_smoothed_signal.txt"))
    print("Window:", name)
    print("Parameters:", parameters)


if __name__ == "__main__":
    main()

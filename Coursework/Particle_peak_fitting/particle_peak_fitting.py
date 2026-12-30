# Finds a particle peak in noisy detector counts, and how certain its energy is
#
# The counts here are made up, so the answer can be compared with the true value.

import numpy as np
import matplotlib.pyplot as plt
from scipy import linalg, optimize


def model_R(E, A):
    """
    Calculates the expected number of particles in each energy bin
    using a linear background and a Gaussian peak.
    """
    A1, A2, A3, A4, A5 = A # Parameters of the model
    A5 = max(abs(A5), 1e-10) # Ensures the peak width is positive and that theres no division by zero
    return np.abs(A1 + A2*(E - A4)) + np.abs(A3)*np.exp(-0.5*(E - A4)**2/A5**2) # Combines the background and Gaussian peak to calculate the expected counts


def neg_log_like(A, E, N):
    """
    Calculates the negative log-likelihood for the Poisson distributed
    particle counts using the expected values from the model.
    """
    R = np.maximum(model_R(E, A), 1e-10) # Expected counts, kept above zero so the logarithm is never undefined
    return np.sum(R - N*np.log(R)) # Returns the negative log-likelihood, excluding constants as they dont affect the fit


def numerical_hessian(f, x, h):
    """
    Calculates the Hessian matrix of second derivatives of f at x
    using central finite differences.
    """
    n = len(x) # Number of parameters
    H = np.zeros((n, n)) # Hessian matrix
    for i in range(n): # Repeats for each row of the Hessian
        for j in range(n): # Repeats for each column 
            ei = np.zeros(n) # Initialises a step in parameter i
            ej = np.zeros(n) # Initialises a step in parameter j
            ei[i] = h[i]
            ej[j] = h[j]
            H[i, j] = (f(x+ei+ej) - f(x+ei-ej) - f(x-ei+ej) + f(x-ei-ej))/(4*h[i]*h[j]) # Calculates the second derivative using finite differences
    return H # Returns the Hessian matrix


def fit_peak(E, N):
    """
    Fits a linear background and Gaussian peak to the particle data,
    returning the peak energy, peak width and uncertainty in the energy.
    Also plots the data and best-fit model.
    """
    dE = E[1] - E[0] # Width of each energy bin
    E_range = np.max(E) - np.min(E) # Total energy range of the data

    # Estimates the initial model parameters 
    n_edge = max(len(E)//10, 1) # Number of bins at each edge
    left = np.mean(N[:n_edge]) # Average counts at the low energy edge
    right = np.mean(N[-n_edge:]) # Average counts at the high energy edge
    A4_0 = E[np.argmax(N)] # Initial peak energy at the bin with the highest particle count
    A1_0 = np.median(N) # Initial estimate of the background level
    A2_0 = (right - left)/E_range # Initial estimate of the background slope
    A3_0 = max(np.max(N) - np.median(N), 1.0) # Initial estimate of the peak height above the background

    # Tries different starting peak widths and keeps the fit with the highest likelihood
    best_res = None # Stores the best fit 
    for A5_0 in [dE, 3*dE, 10*dE, E_range/20]: # Different estimates for the peak width
        start = np.array([A1_0, A2_0, A3_0, A4_0, A5_0]) # Array of initial estimates
        res = optimize.minimize(neg_log_like, start, args=(E, N), method='Nelder-Mead', options={'xatol': 1e-8, 'fatol': 1e-10, 'maxiter': 20000, 'maxfev': 20000}) # Minimises the negative log-likelihood to find the best-fit parameters
        res = optimize.minimize(neg_log_like, res.x, args=(E, N), method='Nelder-Mead', options={'xatol': 1e-8, 'fatol': 1e-10, 'maxiter': 20000, 'maxfev': 20000}) # Improves the fit by restarting the minimiser from the above result
        if best_res is None or res.fun < best_res.fun: # Checks whether the current fit has a lower negative log-likelihood
            best_res = res # Stores the best fit 

    A = best_res.x # Stores the best-fit model parameters
    A4, A5 = A[3], abs(A[4]) # Peak energy and positive peak width

    # Estimates the uncertainty in the peak energy using the Hessian at the best fit
    scales = np.array([abs(A[0]) + 1, (abs(A[0]) + 1)/E_range, abs(A[2]) + 1, A5, A5])
    H = numerical_hessian(lambda p: neg_log_like(p, E, N), A, 0.01*scales) # Calculates the Hessian of the negative log-likelihood at the best fit
    try:
        cov = linalg.inv(H) # Inverts the Hessian to get the parameter covariance matrix
        A4_err = np.sqrt(cov[3, 3]) # Uncertainty in the fitted peak energy
    except linalg.LinAlgError:
        A4_err = np.nan # Gives an undefined uncertainty if the Hessian cannot be inverted

    # Plots the particle data and the best-fit model
    plt.plot(E, N, drawstyle="steps", label="Data") # Plots the measured particle counts
    plt.plot(E, model_R(E, A), color="C1", label="Best fit model") # Plots the expected counts from the fitted model
    plt.xlabel("Energy")
    plt.ylabel("Number of particles") 
    plt.legend() 
    plt.show() 

    return A4, A5, A4_err # Peak energy, peak width and uncertainty in the peak energy


def main():
    # Makes up some detector counts with a peak at a known energy
    rng = np.random.default_rng(1) # fixed seed, same result every run
    true_peak = 62.0
    true_width = 1.5
    energies = np.linspace(0, 100, 400)
    expected_counts = model_R(energies, [20, -0.1, 25, true_peak, true_width])
    counts = rng.poisson(expected_counts)

    peak, width, peak_error = fit_peak(energies, counts)
    print(f"Peak energy: {peak:.2f} +/- {peak_error:.2f} (true value {true_peak})")
    print(f"Peak width: {width:.2f} (true value {true_width})")


if __name__ == "__main__":
    main()

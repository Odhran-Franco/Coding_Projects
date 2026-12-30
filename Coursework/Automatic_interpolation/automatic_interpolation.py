# Draws a curve through a set of data points, choosing the best method by itself
#
# Tests linear interpolation, a smoothing spline and a cubic spline by hiding
# some of the points and seeing which method predicts them best.

import os
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import CubicSpline as cs
from scipy.interpolate import UnivariateSpline as us


def lininterp(X, Y, xnew):
    """
    Linear interpolation of Y over X and
    evaluates the values on an array xnew. It also correctly deals with the
    situation when xnew contains points outside the range covered by X
    """
    ind = np.argsort(X) # Indices to sort the array of Xs
    X_sorted = X[ind] # Sorts X in ascending order
    Y_sorted = Y[ind] # Reorders Y to match X

    # Values at edge cases (start and end of array)
    X_max = X_sorted[-1]
    X_min = X_sorted[0]

    outside = (xnew < X_min) | (xnew > X_max) # Finds requested points outside the data range
    xnew = np.clip(xnew, X_min, X_max) # Clips xnew to the data range

    k = np.searchsorted(X_sorted, xnew)-1 # Finds the index of the left endpoint of the interval xnew is in
    k = np.clip(k, 0, len(X_sorted)-2) # Keeps k within the bounds of the array

    # Constants for formula from lecture
    xk = X_sorted[k]
    xkup = X_sorted[k+1]
    yk = Y_sorted[k]
    ykup = Y_sorted[k+1]

    slopes = (ykup - yk)/(xkup-xk) # Calculates the slopes for interpolation
    Ynew = yk+slopes*(xnew-xk) # Calculates interpolated values

    dydx = slopes.copy() # Calculates derivatives
    dydx[outside] = 0 # Sets derivatives to zero outside the data range

    return Ynew, dydx


K = 10  # number of folds, global to avoid having to pass through other functions later


def split_data(x, y, fold):
    """
    Splits x and y into fitting and test data for
    one fold of cross-validation. It keeps the first and last
    points in the fitting data to avoid extrapolation.
    """
    ind = np.argsort(x) # Indices to sort x
    x, y = x[ind], y[ind] # Sorts x and y together
    pos = np.arange(len(x)) # Indices of all data points
    testsubset = (pos % K) == fold # Select every K-th point for testing
    testsubset[0] = False # Keeps the first point in the fitting subset
    testsubset[-1] = False # Keeps the last point in the fitting subset
    
    fitsubset = ~testsubset # All other points for fitting

    curx, cury = x[fitsubset], y[fitsubset] # List of points for interpolation test
    testx, testy= x[testsubset], y[testsubset] # Known points to test interpolation accuracy

    return curx, cury, testx, testy


def evaluate_predictions_lininterp(x, y):
    """
    Tests linear interpolation using K-fold cross-validation and
    returns the mean square deviation over all held-out points.
    """
    total = 0.0 # Sum of squared errors
    count = 0 # Number of test points
    
    for fold in range(K): # Repeat for every fold
        curx, cury, testx, testy = split_data(x, y, fold) # Gets fitting and test subsets
        predictions,_ = lininterp(curx, cury, testx) # Predicts y values at test x values
        total += np.sum((predictions - testy)**2) # Adds squared differences between predictions and actual values
        count += len(testy) # Number of test points
    
    return total / count # Calculates the mean square error


def spline_mse(x, y, sigma):
    """CV mean square deviation of the smoothing spline for a given noise sigma."""
    total = 0.0 # Sum of squared errors
    count = 0 # Number of test points

    for fold in range(K): # Repeat for every fold
        curx, cury, testx, testy = split_data(x, y, fold) # Gets fitting and test subsets
        Int = us(curx, cury, s=len(curx)*sigma**2) # Sets s = N*sigma^2, since the expected sum of squared noise over N points is N*sigma^2; larger sigma allows more smoothing
        total += np.sum((Int(testx) - testy)**2) # Adds squared differences between predictions and actual values
        count += len(testy) # Number of test points

    return total / count # Calculates the mean square error


def find_best_sigma(x, y):
    """
    Tests a range of noise levels sigma (relative to the data spread) and
    returns the optimal noise level sigma.
    """
    candidate_sigma = np.std(y) * 10**np.linspace(-2.5, -0.2, 24) # Tests noise levels relative to the spread of y to find the best smoothing factor
    best_sigma = candidate_sigma[0] # Initial best noise level
    best_mse = float('inf') # Sets the initial error to infinity

    for sigma in candidate_sigma: # Tests each possible noise level
        mse = spline_mse(x, y, sigma) # Calculates the mean square error for this noise level
        if mse < best_mse: # Checks if this noise level gives a lower error
            best_mse = mse # Finds the lowest mean square error
            best_sigma = sigma # Stores the noise level that gives this error

    return best_sigma # Returns the optimal noise level sigma


def evaluate_predictions_spline(x, y):
    """
    Tests the smoothing spline using K-fold cross-validation and
    returns the mean square deviation over all held-out points.
    """
    sigma = find_best_sigma(x, y) # Finds the optimal noise level

    return spline_mse(x, y, sigma) # Calculates the mean square error using the smoothing spline


def evaluate_predictions_cubic(x, y):
    """
    Tests the cubic spline using K-fold cross-validation and
    returns the mean square deviation over all held-out points.
    """
    total = 0.0 # Sum of squared errors
    count = 0 # Number of test points

    for fold in range(K): # Repeat for every fold
        curx, cury, testx, testy = split_data(x, y, fold) # Gets fitting and test subsets
        Int = cs(curx, cury) # Cubic spline using fitting data
        predictions = Int(testx) # Predicts y values at test x values
        total += np.sum((predictions - testy)**2) # Adds squared differences between predictions and actual values
        count += len(testy) # Number of test points

    return total / count # Calculates the mean square error


def select_method(x, y):
    """
    Compares linear interpolation, smoothing spline and cubic spline
    using cross-validation and returns the method with the lowest error.
    """
    if len(x) < 10: # Too little data to cross-validate, use linear
        return {"linear": 0.0}, "linear"

    try:
        cubic_mse = evaluate_predictions_cubic(x, y) # Calculates the cubic spline mean square error
    except Exception:
        cubic_mse = float('inf') # Sets the error to infinity if the cubic spline fails

    methods = {
        "linear": evaluate_predictions_lininterp(x, y), # Calculates the linear interpolation error
        "smoothing spline": evaluate_predictions_spline(x, y), # Calculates the smoothing spline error
        "cubic spline": cubic_mse # Stores the cubic spline error
    }
    best_method = min(methods, key=methods.get) # Finds the method with the lowest mean square error
    return methods, best_method # Returns all errors and the best method


def interpolate_files(file_xy, file_xnew):
    """
    Reads the data and the x values wanted from two files, plots the curve and
    its derivative, and returns both.
    """
    xnew_orig = np.atleast_1d(np.loadtxt(file_xnew)).astype(float) # Loads the x values to interpolate at and keeps them for plotting

    data = np.loadtxt(file_xy) # Loads the original x and y data
    if data.shape[0] != 2 and data.shape[1] == 2: # Checks if x and y are stored in columns
        data = data.T # Transposes data so x and y are stored in separate rows
    x, y = data # Separates the x and y values

    # Sorts x and averages y values where x values are duplicated
    x, inv = np.unique(x, return_inverse=True) # Sorts the unique x values and records their original indices
    y = np.bincount(inv, weights=y) / np.bincount(inv) # Averages the y values for each unique x value

    xnew = np.clip(xnew_orig, np.min(x), np.max(x)) # Keeps xnew within the data range to avoid extrapolation

    _, best_method = select_method(x, y) # Compares interpolation methods and selects the one with the lowest error

    print("Best Method:", best_method) # Displays the selected interpolation method

    match best_method:
        case "linear":
            ynew, dydx = lininterp(x, y, xnew) # Calculates interpolated values and derivatives using linear interpolation

        case "smoothing spline":
            sigma_opt = find_best_sigma(x, y) # Finds the noise level giving the lowest cross-validation error
            s_opt = len(x) * sigma_opt**2 # Converts the noise level to the smoothing factor s = N*sigma^2
            spline = us(x, y, s=s_opt) # Creates the smoothing spline using all the data
            ynew = spline(xnew) # Calculates interpolated y values
            dydx = spline.derivative()(xnew) # Calculates derivatives at xnew

        case "cubic spline":
            spline = cs(x, y) # Creates the cubic spline using all the data
            ynew = spline(xnew) # Calculates interpolated y values
            dydx = spline.derivative()(xnew) # Calculates derivatives at xnew
    
    outside = (xnew_orig < np.min(x)) | (xnew_orig > np.max(x)) # Finds requested points outside the data range
    dydx[outside] = 0 # Sets derivatives to zero where the interpolated value is held constant
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6)) # Creates separate plots for interpolation and derivatives

    ax1.scatter(x, y, label="Original data") # Plots the original data points
    plot_ind = np.argsort(xnew_orig) # Indices to sort the requested x values for plotting
    ax1.plot(xnew_orig[plot_ind], ynew[plot_ind], color="C1", label="Interpolated curve") # Plots the interpolated values in ascending x order
    ax1.set_xlabel("x") # Labels the x-axis
    ax1.set_ylabel("y") # Labels the y-axis
    ax1.legend() # Displays the plot legend

    ax2.scatter(xnew_orig, dydx) # Plots the derivatives at the requested x values
    ax2.set_xlabel("x") # Labels the x-axis
    ax2.set_ylabel("dy/dx") # Labels the y-axis

    plt.tight_layout() # Adjusts spacing between the plots
    plt.show() # Displays both plots

    return ynew, dydx # Returns the interpolated values and their derivatives


def main():
    folder = os.path.dirname(os.path.abspath(__file__))
    interpolate_files(os.path.join(folder, "example_data.txt"),
                      os.path.join(folder, "example_new_x.txt"))


if __name__ == "__main__":
    main()

# Finds the sine waves hidden in a noisy signal, then predicts it at new times

import os
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit


def fit_sinusoids(filekey):
    """
    Fits the signal with up to five sinusoids, finds them one at a time from the
    biggest FFT peak, and returns the fitted signal at the test times.
    """
    t_input, y_input = np.loadtxt(f"{filekey}_input.txt", unpack=True)
    t_test = np.loadtxt(f"{filekey}_test_input.txt")
    fig, (ax1) = plt.subplots(1, 1, figsize=(10, 5))
    ax1.plot(t_input, y_input)
    ax1.set_xlabel("t [s]")
    ax1.set_ylabel("y(t)")
    plt.show()

    # sum of sinusoids, params holds the amplitude, frequency and phase of each one
    def model(t, *params):
        # *params so curve_fit can pass in any number of parameters
        y = np.zeros_like(t, dtype=float)
        n_sinusoids = len(params) // 3 # each sinusoid has 3 parameters

        for k in range(n_sinusoids): # adds on each sinusoid
            amplitude = params[3*k]
            frequency = params[3*k + 1]
            phase = params[3*k + 2]
            y += amplitude * np.sin(2 * np.pi * frequency * t + phase)
        return y

    sample_spacing = t_input[1] - t_input[0] # time between samples
    n_samples = len(t_input) # number of samples
    padded_length = 16 * n_samples # zero padding gives a finer frequency grid
    frequencies = np.fft.rfftfreq(padded_length, sample_spacing) # frequencies of the padded FFT

    fitted_params = [] # parameters of each sinusoid found so far
    residual = y_input.copy() # part of the signal not fitted yet
    for i in range(5): # looks for up to five sinusoids
        fft_values = np.fft.rfft(residual, padded_length) # FFT of the residual
        spectrum = np.abs(fft_values) # amplitude spectrum
        spectrum[0] = 0.0 # ignores the zero-frequency term

        noise_level = np.median(spectrum) # rough noise level
        peak_index = np.argmax(spectrum) # index of the biggest peak
        if spectrum[peak_index] < 6 * noise_level: # if the biggest peak is just noise, stops
            break

        freq_guess = frequencies[peak_index] # starting guess for frequency
        amp_guess = 2 * spectrum[peak_index] / n_samples # starting guess for amplitude
        phase_guess = np.angle(fft_values[peak_index]) + np.pi / 2 # starting guess for phase, the FFT gives a cosine phase and sin(x + pi/2) = cos(x), so adds pi/2
        guesses = fitted_params + [amp_guess, freq_guess, phase_guess] # sinusoids found so far plus the new one

        try:
            fitted = curve_fit(model, t_input, y_input, p0=guesses, maxfev=20000)[0] # fits all the sinusoids together
        except RuntimeError:
            fitted = np.array(guesses) # if the fit doesn't converge, keeps the guesses

        fitted_params = list(fitted)
        residual = y_input - model(t_input, *fitted_params) # what's left after taking away the fit

    return model(t_test, *fitted_params) # predicted signal at the test times


def main():
    folder = os.path.dirname(os.path.abspath(__file__))
    filekey = os.path.join(folder, "example_signal")
    prediction = fit_sinusoids(filekey)
    t_test = np.loadtxt(f"{filekey}_test_input.txt")

    plt.plot(t_test, prediction)
    plt.xlabel("t [s]")
    plt.ylabel("y(t)")
    plt.title("Predicted signal with the noise removed")
    plt.show()


if __name__ == "__main__":
    main()

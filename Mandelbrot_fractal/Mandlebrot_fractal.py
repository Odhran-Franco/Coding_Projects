import numpy as np
import matplotlib.pyplot as plt

class Mandelbrot:
    """ Defines a class to plot the Mandelbrot set """
    
    def __init__(self, n_x, p_x, n_y, p_y):
        """ Constructs the class with dimensions, ranges, and values for C """
        self.n_x = n_x          # minimum real value
        self.p_x = p_x          # max
        self.n_y = n_y          # minimum imaginary value
        self.p_y = p_y          # max
        
        x_vals = np.linspace(n_x, p_x, 512)  # Generate linearly spaced values along R-axis
        y_vals = np.linspace(n_y, p_y, 512)  # Does the same for the I-axis
        X, Y = np.meshgrid(x_vals, y_vals)
        self.C = X + 1j * Y         # 512x512 grid of all possible values for C
        self.N = np.zeros(self.C.shape, dtype=int)      # Array the same size as C, holds n-count for each point

    def find_n(self):
        """ Calculates n for each point in C """
        max_n = 255  
        
        for i in range(self.C.shape[0]):  # Check n value for all points in self.c
            for j in range(self.C.shape[1]):  
                c = self.C[i, j]
                n = 0
                z = 0
                while abs(z) < 2 and n < max_n:  
                    z = z**2 + c
                    n += 1
                self.N[i, j] = n  # Replace zeroes with n-values

    def plot(self):
        """ Plots the Mandelbrot set """
        plt.imshow(self.N, extent=(self.n_x, self.p_x, self.n_y, self.p_y), interpolation="none", origin="lower", cmap='hot')
        plt.colorbar(label='Iterations to escape')
        plt.xlabel('R-axis')
        plt.ylabel('I-axis')
        plt.title('Mandelbrot Set')
        plt.show()

def main():
    mandelbrot = Mandelbrot(-2.025, 0.6, -1.125, 1.125)
    mandelbrot.find_n()  # Calculate n for all points
    mandelbrot.plot()  # Plot Mandelbrot set

if __name__ == "__main__":
    main()

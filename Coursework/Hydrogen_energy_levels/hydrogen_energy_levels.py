# Energy levels of hydrogen, found by solving the Schrodinger equation as a matrix
#
# Finds the smallest matrix that gives each level to the accuracy asked for.

import numpy as np
from scipy import sparse
from scipy.sparse import linalg as splinalg

# Constants
c1 = 0.03809982  # nm^2 eV
c2 = 1.43996461  # nm eV
r0 = 0.0529177  # nm
rmax = 4.0  # nm

# Explaining some maths: 

# dr = rmax / n
# kinetic energy term = -c1 * d^2/dr^2
# potential energy term = V = -c2 / r
# 
# Tri-Diagonal Hamiltonian Matrix:
#   > second derivative finite difference = (psi[i+1] - 2*psi[i] + psi[i-1]) / dr**2
#   > H * psi[i] = -c1 * [ (psi[i+1] - 2*psi[i] + psi[i-1]) / dr**2 ] + V[i] * psi[i]
#   > main diagonal = 2 * c1 / dr**2 + V
#   > off diagonals = -c1 / dr**2 (repeated N - 1 times)
# 
# eigenvalues of H = allowed energy levels E
# compare with En to check error


def energy_N(level, N):
    """
    Calculates the energy at a given level using an N x N tridiagonal matrix
    to approximate the Hamiltonian.
    """
    dr = rmax/N # Spacing between points in nm
    r = dr*np.arange(1, N+1) # Creates N points from dr to rmax, excluding zero to avoid division by 0
    V = -(c2/r) # Calculates the potential energy at each point
    T_diag = (2*c1)/dr**2 # Diagonal kinetic elements of the matrix
    T_off = -c1/(dr**2) # Off-diagonal elements of the matrix
    diag = T_diag + V # Adds the potential energy to the diagonal elements
    off = [T_off]*(N-1) # Creates the N-1 off-diagonal elements
    H = sparse.diags([off, diag, off], [-1, 0, 1], format='csc') # Creates a tridiagonal Hamiltonian matrix
    vals = splinalg.eigsh(H, k=level, sigma=-20.0, which='LM', return_eigenvectors=False) # Finds the level lowest energy eigenvalues
    Energy_at_level_N = np.sort(vals)[level-1] # Sorts the energies and selects the correct level
    
    return Energy_at_level_N 


def err(level, N):
    """
    Calculates the relative error between the numerical and
    theoretical energy for a given level.
    """
    E_th = -c2/(2*r0*level**2) # Calculates the energy at this level using the formula given
    E_calc = energy_N(level, N) # Calculates the energy using the method above
    err_rel = abs((E_calc - E_th)/E_th) # Relative error
    
    return err_rel 


def calculate_energy_level(level, tol):
    """
    Finds the smallest number of grid points needed to calculate
    the energy at a given level within the required relative error.
    """
    Nmax = 2**17 # Maximum matrix size
    lo = level+1 # Ensures that the lower bound for N is > k for eigsh
    hi = lo # Starting test size for N

    while err(level, hi) > tol: # Increases N until the error is within the tolerance
        lo = hi # Stores the N that failed the tolerance test
        hi *= 2 # Doubles N
        if hi > Nmax: # Checks if the maximum N has been exceeded
            return Nmax, energy_N(level, Nmax) # Returns the energy at the maximum grid size as a safety barrier 

    while (hi-lo) > 1: # Searches for the smallest N between hi and lo within tolerance
        mid = (lo+hi)//2 # Tests the midpoint between hi and lo rounding down
        if err(level, mid) > tol: # Checks if the error exceeds the tolerance
            lo = mid 
        else:
            hi = mid 
            
    return hi, energy_N(level, hi) # Matrix size and calculated energy


def main():
    tolerance = 0.001
    for level in range(1, 4):
        N, energy = calculate_energy_level(level, tolerance)
        theory = -c2/(2*r0*level**2)
        print(f"Level {level}: {energy:.4f} eV (theory {theory:.4f} eV) using a {N} x {N} matrix")


if __name__ == "__main__":
    main()

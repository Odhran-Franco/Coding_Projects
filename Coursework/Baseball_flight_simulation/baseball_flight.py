# The physics of a baseball in flight, with gravity, air resistance and spin
#
# The constants and the baseball_flight function were given as part of my
# Numerical Recipes course. The other files in this folder use them.

import numpy as np

# baseball constants
m = 0.1453 # mass in kg
c = 23.23  # circumference in cm
r = c / 2 / np.pi / 100 # radius in m
A = np.pi * (r)**2 # cross-sectional area in m^2

# drag coefficients
CD0 = 0.2973
CD1 = 0.02923

# lift coefficients
CL0 = 0.5833
CL1 = 2.3333
CL2 = 1.1203

# Earth-related constants
rhoE = 1.183 # air density at sea level kg/m^3
g = 9.806653 # gravitational acceleration m/s^2


def baseball_flight(t, f, wind=None, omega=None, drag=True, magnus=True):
    """
    Returns the rate of change of the ball's position and velocity.
    f is (x, y, z, vx, vy, vz), wind is in m/s and omega is the spin in rotations/s.
    """

    if wind is None:
        wind = np.zeros(3)
        
    if omega is None:
        omega = np.zeros(3)
    omega_mag = np.linalg.norm(omega)
    
    if omega.any():
        omega_unit = omega / omega_mag
    else:
        omega_unit = np.zeros(3)

    vals = np.zeros(f.shape)
    vals[0] = f[3]
    vals[1] = f[4]
    vals[2] = f[5]

    vx = f[3] - wind[0]
    vy = f[4] - wind[1]
    vz = f[5] - wind[2]
    v2 = vx**2 + vy**2 + vz**2
    vmag = np.sqrt(v2)
    vunit_x = vx / vmag
    vunit_y = vy / vmag
    vunit_z = vz / vmag

    # drag force
    if drag:
        CD = CD0 + CD1 * omega_mag / (1000 / 60)
        Fd = -0.5 * CD * A * rhoE * v2
    else:
        Fd = 0

    if magnus:
        spin = r * omega_mag / vmag
        CL = (CL2 * spin) / (CL0 + CL1 * spin)
        FM = 0.5 * CL * A * rhoE * v2
    else:
        FM = 0

    vals[3] = (Fd * vunit_x + FM * (omega_unit[1] * vunit_z - omega_unit[2] * vunit_y)) / m
    vals[4] = (Fd * vunit_y + FM * (omega_unit[2] * vunit_x - omega_unit[0] * vunit_z)) / m
    vals[5] = (Fd * vunit_z + FM * (omega_unit[0] * vunit_y - omega_unit[1] * vunit_x)) / m - g

    return vals

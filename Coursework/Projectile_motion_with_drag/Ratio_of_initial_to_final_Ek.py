import math 
import matplotlib.pyplot as plt

# Global constants
g = 9.81  # m/s²
mass = 1  # kg

def set_initial(v_initial, theta):
    """Set initial conditions"""
    x = 0
    y = 0
    theta_rad = math.radians(theta)
    vx = v_initial * math.cos(theta_rad)
    vy = v_initial * math.sin(theta_rad)
    return x, y, vx, vy

def acceleration(vx, vy, beta):
    """Calculate the acceleration with air resistance."""
    v = math.sqrt(vx**2 + vy**2)
    ax = -beta*v*vx
    ay = (-beta*v*vy)-g  
    return ax, ay

def step_forward(x, y, vx, vy, beta, delta_t):
    """Find final velocity for needed ratio"""
    vx_values = [vx]
    vy_values = [vy]
    
    while y >= 0:
        ax, ay = acceleration(vx, vy, beta)
        vx += ax * delta_t
        vy += ay * delta_t
        x += vx * delta_t
        y += vy * delta_t
        vx_values.append(vx)
        vy_values.append(vy)
        
    return vx_values, vy_values

def kinetic_energy_ratio(v_initial, vx_values, vy_values):
    """Calculate the ratio of final to initial kinetic energy."""
    v_final = math.sqrt(vx_values[-1]**2 + vy_values[-1]**2)
    k_initial = 0.5 * mass * v_initial**2
    k_final = 0.5 * mass * v_final**2
    ratio = k_final / k_initial
    return ratio

def plot_energy_ratio(v_initial, beta, delta_t):
    """Main program to compute and plot Kf/Ki ratio vs launch angle."""
    print("K_f/K_i ratios for (v0, beta, delta_t) = ({0}, {1}, {2})".format(v_initial, beta, delta_t))
    # x and y points
    thetas = []
    ke_ratios = []

    angle_res = 1  # 1 degree accuracy
    for theta in range(0, 91, angle_res):  # 0 to 90 degrees inclusive
        
        # finding all kinetic energy ratios for all theta
        x, y, vx, vy = set_initial(v_initial, theta)
        vx_values, vy_values = step_forward(x, y, vx, vy, beta, delta_t)
        ratio = kinetic_energy_ratio(v_initial, vx_values, vy_values)
        
        thetas.append(theta)
        ke_ratios.append(ratio)

    # Plotting the graph
    plt.plot(thetas, ke_ratios, "r")
    plt.title("Ratio of Final-to-Initial Kinetic Energies")
    plt.xlabel(r'Launch Angle $\theta$ (degrees)')
    plt.ylabel(r'K$_f$/K$_i$')
    plt.xlim(0, 90)
    plt.grid()
    plt.show()

# Interactive inputs
v_initial = float(input("Initial velocity (m/s): "))
beta = float(input("Normalized drag coefficient: "))
delta_t = float(input("Time step (s): "))

plot_energy_ratio(v_initial, beta, delta_t)
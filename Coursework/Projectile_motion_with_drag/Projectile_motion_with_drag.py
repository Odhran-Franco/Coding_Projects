import math 
import matplotlib.pyplot as plt

# Global constants
g = 9.81

def set_initial(v_initial, theta):
    """Set initial conditions"""
    x = 0           # x = 0, y = 0 at t = 0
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
    """Find x and y values"""
    x_values = [x]
    y_values = [y]
    
    while y >= 0:
        ax, ay = acceleration(vx, vy, beta)
        vx += ax * delta_t
        vy += ay * delta_t
        x += vx * delta_t
        y += vy * delta_t

        x_values.append(x)
        y_values.append(y)
    
    return x_values, y_values

def plot_trajectory(v_initial, theta, beta, delta_t):
    """Main function to plot the trajectory."""
    print(f"Trajectory for (v0, theta, beta, delta_t) = ({v_initial}, {theta}, {beta}, {delta_t})")
    # Recording initial conditions
    
    # Set initial conditions for function
    x, y, vx, vy = set_initial(v_initial, theta)
    
    # Find points to plot
    x_values, y_values = step_forward(x, y, vx, vy, beta, delta_t)
    
    # Plot graph
    plt.plot(x_values, y_values, "r")
    plt.title("Trajectory of Particle with Air Resistance")
    plt.xlabel("Distance (m)")
    plt.ylabel("Height (m)")
    plt.grid()
    plt.show()

# ask for the rest of initial conditions
v_initial = float(input("Initial velocity (m/s): "))
theta = float(input("Launch angle (degrees): "))
beta = float(input("Normalized drag coefficient: "))
delta_t = float(input("Time step (s): "))

#run the whole thing
plot_trajectory(v_initial, theta, beta, delta_t)

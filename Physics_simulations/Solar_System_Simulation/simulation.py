import json     
import math
import matplotlib.pyplot as plt

    # Import the folders files
from alignment_periods import find_alignments
from create_class import Body
from integration_techniques import beeman_step, euler_cromer_step, direct_euler_step
from forces import compute_accelerations
from orbital_periods import calculate_period
from energy import calculate_total_energy, write_energy_to_file 
from animation import SolarSystemAnimation  

    # Global variables
G = 6.67430e-11  
default_integration_method = beeman_step     # Change to euler_cromer_step or direct_euler_step to switch methods

def Celestial_bodies(file):
    """ Method to create all bodies with the data from the json file """
    
    f = open(file)
    data = json.load(f)
    f.close()       # Close the file after the data has been read
    
    bodies = [] 
    
        # Add sun to bodies
    sun_data = data["sun"]
    sun = Body(
        name = sun_data["name"],
        mass = sun_data["mass"],
        radius = sun_data["radius"],
        colour = sun_data["colour"],
        visual_radius = sun_data["visual_radius"],   
        position = [0.0, 0.0],
        velocity = [0.0, 0.0]
    )

    bodies.append(sun)

        # Add the planets to bodies
    for d in data["planets"]:
        v = math.sqrt(G * sun.mass / d["radius"])
        planet = Body(
            name = d["name"],
            mass = d["mass"],
            radius = d["radius"],
            colour = d["colour"],
            visual_radius = d["visual_radius"],  
            position = [d["radius"], 0.0],
            velocity = [0.0, v]
        )
        bodies.append(planet)

    return bodies  

def run_simulation(bodies, timestep, sim_length, integration_method):
    """ Method to run the simulation and get position and velocity values"""
    
    compute_accelerations(bodies, G)    # Compute accelerations for the beeman method here
    
    positions = []
    velocities = []

        # Create an empty list for each body's traits
    for i in range(len(bodies)):
        positions.append([])
        velocities.append([])

        # Store initial positions and velocities
    for i, body in enumerate(bodies):
        positions[i].append([body.position[0], body.position[1]])
        velocities[i].append([body.velocity[0], body.velocity[1]])

        # Calculate new positions and velocities
    for _ in range(sim_length):
        integration_method(bodies, timestep, G)  # use the method passed into the function
        for i, body in enumerate(bodies):
            positions[i].append([body.position[0], body.position[1]])   # Append positions and velocities with the values throughout the simulation
            velocities[i].append([body.velocity[0], body.velocity[1]])

    return positions, bodies, velocities

def plot_energy(x_data, y_data, title, 
                skip_initial, window_size):
    """Method to plot total energy over time with a second zoomed in plot """
    
        # Plot of total energy against time for the entire simulation
    plt.figure(figsize=(12, 6))
    plt.plot(x_data, y_data, color='#3B413C', linewidth=1)
    plt.title(title)
    plt.xlabel("Time step")
    plt.ylabel("Total Energy (J)")
    plt.grid(True, linestyle='--', alpha=0.6)   # Improve readibility
    
    y_min = min(y_data)
    y_max = max(y_data)
    margin = (y_max - y_min) * 0.05     
    plt.ylim(y_min - margin, y_max + margin)    # To scale the Y-axis
    plt.show()
    
        # Zoomed in plot
    plt.figure(figsize=(12, 6))
    
        # Parameters for a range of x,y values where periodic nature is visible where the initial drop in energy is also skippied 
    x_windowed = x_data[skip_initial:(skip_initial + window_size)]
    y_windowed = y_data[skip_initial:(skip_initial + window_size)]
    
    plt.plot(x_windowed, y_windowed, color='#3B413C', linewidth=0.8)    # With modified x-axis limits to show variation clearly
    plt.title("Zoomed-in " + title)
    plt.xlabel("Time step")
    plt.ylabel("Total Energy (J)")
    plt.grid(True, linestyle='--', alpha=0.6)   # Improve readibility
    
    y_range_win = max(y_windowed) - min(y_windowed)     # Range of y values to consider
    margin_y = y_range_win * 0.1  # Extra space around the plotted data
    plt.ylim(min(y_windowed) - margin_y, max(y_windowed) + margin_y)    # Modified y-axis limits to show variation clearly
    
    plt.show()
    
def plot_energy_comparison(method_names, initial_energy, final_energy):
    """Plot initial and final energy for each integration method """
    
    x = list(range(len(method_names)))  # positions for the bars
    x1 = []
    x2 = []
    
    for y in x:     # Create the list of positions for the bars to match their thickness
        x1.append(y - 0.35/2)
        x2.append(y + 0.35/2)
        
    plt.figure(figsize=(12, 6))
    
        # Plot initial and final energies with offsets
    plt.bar(x1, initial_energy, 0.35, label='Initial', color='#3B413C')
    plt.bar(x2, final_energy, 0.35, label='Final', color='#94D1BE')
    
    plt.xticks(x, method_names)
    plt.title("Initial vs Final Total Energy")
    plt.xlabel("Method")
    plt.ylabel("Total Energy")
    plt.grid(True, linestyle='--', alpha=0.6)   # Improve readibility
    plt.legend()
    
    plt.show()

def main(animation_method=default_integration_method):
    
    editing_factor = 1     # Scaling factor for the timestep 
    dt = 60*60*24*editing_factor    # Timestep in seconds (1 day * editing_factor)
    steps = 10000      # Number of steps in the simulation 

        # List of numerical integration methods to test as well as names for the graphs
    methods = [("Beeman", beeman_step), ("Euler-Cromer", euler_cromer_step), ("Direct_Euler", direct_euler_step)]
    
        # Lists to store energy data for plotting
    method_and_total_energies = []      
    initial_energy = []    
    final_energy = []      
    
    for name, method in methods:   # Run the simulation for each integration method
        
        bodies = Celestial_bodies("parameters_solar.json")
        positions, bodies, velocities = run_simulation(bodies, dt, steps, method)
        total_energies = calculate_total_energy(bodies, positions, velocities, G)
        method_and_total_energies.append((name, total_energies))
        initial_energy.append(total_energies[0])
        final_energy.append(total_energies[-1])
        
            # Write energy data to file periodically
        write_energy_to_file(total_energies, dt, f"Energy_for_{name}_Method.txt")

            # Animate and run experiments only for the method selected in animation_method
        if method == animation_method:
            anim = SolarSystemAnimation(bodies, positions)      # Animate the solar system
            anim.run()

            alignments = find_alignments(positions, dt, threshold_deg=5)    # Find planetary alignments
            
            if len(alignments) == 0:
                print("\nNo alignments occurred, try increasing the simulation length\n")
            
            dt_in_days = dt / (24 * 3600)
            periods = calculate_period(positions, dt_in_days)    # Calculate orbital periods for each planet

                # Print the periods to the terminal
            print("\nOrbital Periods:")
            print(f"\n{'Planet:':<15}{'Period (years):':<15}")
            for i, p in periods:
                planet_name = bodies[i].name
                print(f"{planet_name:<15}{p:<15.3f}")
    
        # Plot energy over time for each method    
    for method, total_energies in method_and_total_energies:
        plot_energy(range(len(total_energies)), total_energies, 
            f"{method.replace('_',' ')} Energy Over Time",      # For neater titles
            skip_initial=10,   # Parameters for the zoomed in plot
            window_size=2000    
        )
    
        # Plot initial vs final energy for comparison
    method_names = []
    
    for name, _ in methods:
        method_names.append(name.replace('_',' '))      # For neater titles
        
    plot_energy_comparison(method_names, initial_energy, final_energy)

if __name__ == "__main__":  # Guard to allow importing without running
    main()    # Run the simulation
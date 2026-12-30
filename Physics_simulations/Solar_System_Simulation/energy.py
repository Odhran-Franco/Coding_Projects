import math

def calculate_total_energy(bodies, positions, velocities, G):
    """ Method to calculate and store the total energy of the system at all timesteps """

    total_energies = []
    
        # A nested loop that calculates potential and kinetic energy at each timestep and stores the sum of the two in total_energies
    for x in range(len(velocities[0])):
        
        kinetic = 0     
        for i, body in enumerate(bodies):   # Calculate kinetic energy of all bodies
            v_squared = (velocities[i][x][0])**2 + (velocities[i][x][1])**2
            kinetic += 0.5 * body.mass * v_squared
        
        potential = 0
        for i in range(len(bodies)):    # Calculate potential energy of all bodies
            for j in range(i+1, len(bodies)):
                r = math.sqrt(
                    (positions[j][x][0]-positions[i][x][0])**2 +
                    (positions[j][x][1]-positions[i][x][1])**2
                )
                if r > 1e-6:    # To avoid division by 0 and huge spikes in energy
                    potential -= G * bodies[i].mass * bodies[j].mass / r
        
        total_energies.append(kinetic + potential)
    
    return total_energies

def write_energy_to_file(total_energies, timestep_seconds, filename="energy_data.txt"):
    """Write total energy data to a file with time in years."""
    
    f = open(filename, 'w')     # Open a file in write mode
    f.write("Time (days)         Total Energy (J)\n")  # Formatting the titles
    for t, energy in enumerate(total_energies):
        time_in_days = t * timestep_seconds / (3600 * 24)
        f.write(f"{time_in_days:8.3f}           {energy:.12e}\n")     # Write in energies at every timestep
        
    f.close()       # Close the file after the data has been read

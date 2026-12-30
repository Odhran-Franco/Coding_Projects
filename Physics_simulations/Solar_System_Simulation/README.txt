    Files:

simulation.py              - Runs the simulation and contains methods to plot data and read data from the json file.
alignment_periods.py       - Detects planetary alignments and reads the data found into a created file.
animation.py               - Animates the solar system.
create_class.py            - Defines the Body class.
energy.py                  - Calculates the total energy of the system throughout the simulation and reads the data found into a created file.
forces.py                  - Computes gravitational accelerations at a timestep.
integration_techniques.py  - Beeman, Euler-Cromer, and Direct Euler methods of integration.
orbital_periods.py         - Calculates orbital periods for all planets.
parameters_solar.json      - Contains all of the characteristic data of the celestial bodies in the simulation.


    Project Elements:

Solar System Simulation:
    Run simulation.py and it will animate the solar system using the beeman method by default.

Experiment 1 (Orbital Periods):
    Run simulation.py and it will print the periods of the planets in the terminal.

Experiment 2 (Energy Conservation):
    Run simulation.py and it will run the simulation for all integration techniques and plot their total energy over time as well as saving this data to a created file.

Experiment 4 (Planetary Alignment):
    Run simulation.py and it will save all alignment information to a created file, including the time of alignment, the mean angle and the difference between the planets angles and the mean.


    Configurable Parameters in simulation.py:

In the main() function of simulation.py, the following parameters can be adjusted:

- editing_factor : Scaling factor for the timestep (default = 1).
- dt : Timestep in seconds.
- steps : Number of steps in the simulation (default = 10000). 
          For detecting planetary alignments, it is recommended to run around 10 million steps at the default timestep/dt.

- integration_technique : (default = beeman_step)
         To change the method, modify the variable at the top of simulation.py called integration_technique to one of the methods below:
        - beeman_step      
        - euler_cromer_step
        - direct_euler_step

All other simulation parameters (masses, radii, orbital distances, colours) can be edited in parameters_solar.json.
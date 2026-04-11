import math

def compute_accelerations(bodies, G):
    """ Method to compute gravitational accelerations for all bodies and stores previous accelerations for Beeman step integration """
    
    for b in bodies:    # Loop over all bodies to reset accelerations and update their history
        b.prev_prev_acceleration = b.prev_acceleration.copy()   # Stores prev_prev acceleration for the Beeman-method
        b.prev_acceleration = b.acceleration.copy()     # Stores previous acceleration for the Beeman-method
        b.acceleration = [0.0, 0.0]     # Reset for new loop

    for x in bodies:     # Nested loop to calculate acceleration from the forces of all bodies on each other
        for y in bodies:
            if x is y:      # stops bodies from exerting force on themselves
                continue
            
                # Distances between masses
            x_distance = y.position[0] - x.position[0]
            y_distance = y.position[1] - x.position[1]

            distance = math.sqrt((x_distance)**2 + (y_distance)**2)

            if distance < 5e-5:         # Avoid 0 in the denominator and huge spikes in acceleration
                continue  

            acceleration = (G * y.mass) / (distance**2)
            x.acceleration[0] += acceleration * x_distance / distance   # Add the contributions from these interactions to the acceleration values of the bodies
            x.acceleration[1] += acceleration * y_distance / distance
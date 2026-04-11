from forces import compute_accelerations

def beeman_step(bodies, timetep, G):
    """ Beeman step integration """
    
    for b in bodies:    # Update positions
        b.position[0] += b.velocity[0] * timetep + (1/6)*(4*b.acceleration[0] - b.prev_acceleration[0])*timetep**2
        b.position[1] += b.velocity[1] * timetep + (1/6)*(4*b.acceleration[1] - b.prev_acceleration[1])*timetep**2

    compute_accelerations(bodies, G)    # Compute accelerations at these new positions to find velocities

    for b in bodies:    # Update velocities (acceleration is now a(t+dt) as we computed accelerations above)
        b.velocity[0] += (1/6)*(2*b.acceleration[0] + 5*b.prev_acceleration[0] - b.prev_prev_acceleration[0]) * timetep
        b.velocity[1] += (1/6)*(2*b.acceleration[1] + 5*b.prev_acceleration[1] - b.prev_prev_acceleration[1]) * timetep

def euler_cromer_step(bodies, timestep, G):
    """ Euler-Cromer step integration """
    
    compute_accelerations(bodies, G)    # Compute acceleration
    
    for b in bodies:    # Update positions and velocities
        b.velocity[0] += b.acceleration[0] * timestep
        b.velocity[1] += b.acceleration[1] * timestep
        
        b.position[0] += b.velocity[0] * timestep
        b.position[1] += b.velocity[1] * timestep

def direct_euler_step(bodies, timestep, G):
    """ Direct Euler step integration """
    
    compute_accelerations(bodies, G)    # Compute acceleration
    
    for b in bodies:    # Update positions and velocities
        b.position[0] += b.velocity[0] * timestep
        b.position[1] += b.velocity[1] * timestep
        b.velocity[0] += b.acceleration[0] * timestep
        b.velocity[1] += b.acceleration[1] * timestep
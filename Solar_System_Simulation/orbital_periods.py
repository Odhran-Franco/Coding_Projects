def calculate_period(positions, timestep_in_days):
    """ Calculate orbital periods for each planet from position data """
    
    periods = []
    
    for i in range(1, len(positions)):        # loop over planets, skipping the sun
        
        for t in range(1, len(positions[i])):  # loop over time, skipping the initial positions
                # Get Sun's position at this timestep
            sun_y = positions[0][t][1]
            sun_y_prev = positions[0][t-1][1]
            
                # Planet position relative to Sun
            y_rel_cur = positions[i][t][1] - sun_y
            y_rel_prev = positions[i][t-1][1] - sun_y_prev
            
            if y_rel_prev < 0 and y_rel_cur >= 0:   # Find the exact timestep where the planets cross the x-axis from below
                fraction = -y_rel_prev / (y_rel_cur - y_rel_prev)
                exact_time = ((t - 1) + fraction) * timestep_in_days
                period_in_years = exact_time / 365.25
                periods.append((i, period_in_years))
                break
            
    return periods
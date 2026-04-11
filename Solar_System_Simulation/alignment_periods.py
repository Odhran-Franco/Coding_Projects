import math

def find_alignments(positions, timestep, threshold_deg=5):
    """ Method to find planetary alignments within a threshold of their mean angle """
    
    threshold_rad = math.radians(threshold_deg)     # Switches degree threshold to radians for maths
    timestep_in_years = timestep / (60 * 60 * 24 * 365)    

    cooldown_steps = 1000     # Cooldown between alignment detection to stop function from detecting the same alignment multiple times
    alignments = []
    last_step = None

    skip_initial = 1000  # Skip the initial alignment due to initial positions
    
    planet_names = ["Mercury", "Venus", "Earth", "Mars", "Jupiter"]     # For the file below

    file = open("alignment_information.txt", "w")      # Opens a file to save alignment angles to verify alignments
    file.write("Planetary Alignment Information:\n")
    file.write(f"Alignment threshold: {threshold_deg} degrees\n\n")

    for t in range(skip_initial, len(positions[0])):    # Calculate the mean angle of all planets and check if they are aligned
        angles = []
        cos_list = []      # Use sin and cos to find the mean angle so we can avoid the issue of 360 degrees circling back to 1 degree
        sin_list = []

        sun_x, sun_y = positions[0][t]    # Get Sun's position at this timestep 

        for i in range(1, len(positions)): # Get angles for each planet at timestep t relative to the Sun to avoid false alignments
            x = positions[i][t][0] - sun_x
            y = positions[i][t][1] - sun_y
            angle = math.atan2(y, x)    # atan2 gives answers in range of +-pi

            angles.append(angle)
            cos_list.append(math.cos(angle))
            sin_list.append(math.sin(angle))

        mean_x = sum(cos_list) / len(cos_list)
        mean_y = sum(sin_list) / len(sin_list)
        mean_angle = math.atan2(mean_y, mean_x)        # Calculates the mean angle at timestep t

        all_aligned = True     
        max_deviation = 0
        deviations = []

        for a in angles:    # Check if planets angles are within the threshold of alignment
            difference_from_mean = abs(a - mean_angle)
            difference_from_mean = min(difference_from_mean, 2 * math.pi - difference_from_mean)    # This accounts for the wraparround issue
            deviations.append(difference_from_mean)
            max_deviation = max(max_deviation, difference_from_mean)    # Store the biggest deviation to print

            if difference_from_mean > threshold_rad:    # Check that the difference for each angle is within the threshold
                all_aligned = False
                break

        if all_aligned == True:
            time_in_years = t * timestep_in_years   # Record time of alignment in years

            if last_step is None or (t - last_step) > cooldown_steps:   # Check that this alignment has not already been recorded and record it
                alignments.append((time_in_years, math.degrees(max_deviation)))
                last_step = t
                
                # Write alignment data to file
                file.write("- "*200)
                file.write(f"\n\nAlignment {len(alignments)} at Year {time_in_years:.2f}:\n\n")
                file.write(f"Mean angle (deg): {math.degrees(mean_angle):.3f}\n")
                file.write(f"Maximum deviation (deg): {math.degrees(max_deviation):.3f}\n\n")
                
                file.write(f"{'Planet:':<18}{'Angle (deg):':<18}{'Diff from mean (deg):':<18}\n")
                
                for i, angle in enumerate(angles):      # Print planetary angular data to verify alignments
                    angle_deg = math.degrees(angle)
                    diff_deg = math.degrees(deviations[i])
                    file.write(f"{planet_names[i]:<18}{angle_deg:<18.3f}{diff_deg:<18.3f}\n")

                file.write("\n")
    
    file.write("- "*150+"\n")   # Formatting
    file.write(f"\nTotal alignments detected: {len(alignments)}\n")
    
    intervals = []
    
    if len(alignments) > 1:     # Calculate average time between alignments
        for i in range(len(alignments)-1):
            interval = alignments[i+1][0] - alignments[i][0] 
            intervals.append(interval)
        avg_interval = sum(intervals) / len(intervals)
        file.write(f"Average time between alignments: {avg_interval:.1f} years\n")
    
    file.close()    # Close the file
       
    return alignments
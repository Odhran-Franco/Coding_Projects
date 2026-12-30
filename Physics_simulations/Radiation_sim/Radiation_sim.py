import random

class Rad_sim:
    """ Defines a class for the radiation simulation """
    def __init__(self, n, decay_constant, timestep):
        """ Initialises the class with key characteristics """         
        self.decay_constant = decay_constant
        self.timestep = timestep
        self.n = n  # Dimension of array    
        self.grid = []  # Generates array as list of lists
        for i in range(n):
            ones_row = [1]*n
            self.grid.append(ones_row)

    def __str__(self):
        """ Generates the array as an nxn string of 1s or 0s """
        s = ""
        for row in self.grid:
            for point in row:
                s += f"{point} " # Turns each integer in the array into a string
            s += f"\n"      # New line after every row
        return s
    
    def decay(self):
        """ Checks each element to see if it decays"""
        p = self.decay_constant*self.timestep # Probability it decays
        decay_count = 0
        
        for i in range(len(self.grid)):         # Check every element of the array
            for j in range(len(self.grid[i])):
                if self.grid[i][j] == 0:
                    decay_count += 1    # To find half life
                else:
                    if random.random() <= p:    # Roll a "dice" to see if it decays
                        self.grid[i][j] = 0
        return decay_count

def main():
    n = int(input("Enter grid dimension n: "))          # Prompt user for inputs
    decay_constant = float(input("Enter decay constant lambda: "))
    timestep = float(input("Enter timestep dt: "))

    sim = Rad_sim(n, decay_constant, timestep)    # Create simulation 

    initial_nuclei = n * n
    half_nuclei = initial_nuclei / 2
    time = 0.0

    while True:             # Checks when to end simulation (T 1/2)
        decayed = sim.decay()   # Simulate decay for your inputted timestep, incrementing that timestep until half decay in a single timestep
        time += timestep

        if decayed >= half_nuclei:
            break

    print("\nFinal grid:")          # Print results
    print(sim)

    print(f"Initial undecayed nuclei: {initial_nuclei}")
    print(f"Final undecayed nuclei: {initial_nuclei - decayed}")
    print(f"Simulated half-life: {time}")
    print(f"Actual half-life: {0.693 / decay_constant}")


if __name__ == "__main__":
    main()

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

class SolarSystemAnimation:
    """ Class to animate the simulation """
    
    def __init__(self, bodies, positions):  # Initialise the class storing all inputs and defining all attributes
        self.bodies = bodies
        self.positions = positions
        self.patches = []

    def animate(self, t):   # Method to move all bodies to their positions at timestep t
        for b, body in enumerate(self.bodies):
            x, y = self.positions[b][t]     # Assign new positions from those stored in positions
            self.patches[b].center = (x, y) # Update these positions as centres of the bodies
        return self.patches

    def init(self):     # Return patches for the first frame as we are blitting
        return self.patches

    def run(self):
        fig, ax = plt.subplots()
        ax.axis("scaled")
        max_radius = max([b.radius for b in self.bodies])
        ax.set_xlim(-1.1*max_radius, 1.1*max_radius)
        ax.set_ylim(-1.1*max_radius, 1.1*max_radius)
        ax.set_xlabel("x position (m)")
        ax.set_ylabel("y position (m)")
        ax.set_title("Solar System Simulation")

            # Create a circle for each body and add to the axes in their initial positions
        for b in self.bodies:   
            patch = plt.Circle((b.position[0], b.position[1]),
                               b.visual_radius,
                               color=b.colour,
                               animated=True)
            ax.add_patch(patch)
            self.patches.append(patch)
            
            # Animate the simulation
        self.anim = FuncAnimation(fig, self.animate, init_func=self.init, frames=len(self.positions[0]), interval=50, blit=True, repeat=False)
        plt.show()
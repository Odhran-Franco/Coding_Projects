class Body:
    """ Class to create a body object with the attributes shown below """
    
    def __init__(self, name, mass, radius, visual_radius, colour, position, velocity):   
        """ Initialise the class storing all inputs and defining all attributes needed """
        
        self.name = name
        self.colour = colour
        self.mass = mass
        self.radius = radius  
        self.visual_radius = visual_radius
        self.position = position
        self.velocity = velocity
        self.acceleration = [0.0, 0.0]
        self.prev_acceleration = [0.0, 0.0]     # prev and prev_prev acceleration needed for Beeman step integration
        self.prev_prev_acceleration = [0.0, 0.0]
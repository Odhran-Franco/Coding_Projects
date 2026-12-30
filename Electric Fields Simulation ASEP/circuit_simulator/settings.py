# Settings used by all the other files (change these and run main.py again)

NUMBER_OF_BOXES = 240        # Boxes around the loop (keep it a multiple of BOXES_PER_SEGMENT)
BOXES_PER_SEGMENT = 5        # Boxes grouped together to get one charge density

FORWARD_CHANCE = 0.9         # Chance of hopping forward in the wire
BACKWARD_CHANCE = 0.1        # Chance of hopping backward in the wire

LOOP_WIDTH = 4.0
LOOP_HEIGHT = 2.0
WIRE_THICKNESS = 0.12        # Stops the fields going to infinity on the wire

SWEEPS_PER_FRAME = 20        # Bigger = the simulation runs faster
MEMORY = 0.98                # Closer to 1 = smoother graphs, but slower to react

# Worked out from the settings above
LOOP_LENGTH = 2 * (LOOP_WIDTH + LOOP_HEIGHT)
BOX_LENGTH = LOOP_LENGTH / NUMBER_OF_BOXES

if NUMBER_OF_BOXES % BOXES_PER_SEGMENT != 0:
    raise ValueError("NUMBER_OF_BOXES has to be a multiple of BOXES_PER_SEGMENT")
if FORWARD_CHANCE + BACKWARD_CHANCE > 1:
    raise ValueError("FORWARD_CHANCE + BACKWARD_CHANCE can't be more than 1")

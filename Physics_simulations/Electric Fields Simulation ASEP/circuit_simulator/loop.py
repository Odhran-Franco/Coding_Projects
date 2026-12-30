# The shape of the circuit

from settings import LOOP_HEIGHT, LOOP_LENGTH, LOOP_WIDTH


def position_on_loop(distance):
    """Turns a distance along the wire into an (x, y) point.
    Starts at the bottom middle and goes clockwise."""
    half_width = LOOP_WIDTH / 2
    half_height = LOOP_HEIGHT / 2
    distance = distance % LOOP_LENGTH

    # Bottom side, from the middle to the left corner
    if distance < half_width:
        return -distance, -half_height
    distance = distance - half_width

    # Left side, going up
    if distance < LOOP_HEIGHT:
        return -half_width, -half_height + distance
    distance = distance - LOOP_HEIGHT

    # Top side, going right
    if distance < LOOP_WIDTH:
        return -half_width + distance, half_height
    distance = distance - LOOP_WIDTH

    # Right side, going down
    if distance < LOOP_HEIGHT:
        return half_width, half_height - distance
    distance = distance - LOOP_HEIGHT

    # Bottom side, from the right corner back to the middle
    return half_width - distance, -half_height


def distance_between(first, second):
    """Finds the shortest distance along the wire between two points."""
    gap = abs(first - second) % LOOP_LENGTH
    return min(gap, LOOP_LENGTH - gap)

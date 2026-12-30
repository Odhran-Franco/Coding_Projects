# The parts you can add to a circuit
#
# Every part is a Component, so they all have the same methods.
# Each part only rewrites the methods where it is different from plain wire.
#
# To make your own part, copy one of these classes and change it. For example:
#
#     class Bulb(Resistor):
#         """A resistor that looks like a bulb."""
#         colour = "gold"
#         default_name = "bulb"

import random
import numpy as np
from loop import distance_between, position_on_loop
from settings import BOX_LENGTH, LOOP_HEIGHT, LOOP_LENGTH, LOOP_WIDTH


class Component:
    """Any part of the circuit. On its own it acts like plain wire."""

    colour = "grey"
    default_name = "wire"
    has_gap = False    # True if charges have to cross a gap in the middle of the part

    def __init__(self, position, length=0.3, name=None):
        """Sets where the part is and how long it is."""
        if length < BOX_LENGTH:
            raise ValueError("A part has to be at least one box long (" + str(BOX_LENGTH) + ")")
        self.position = position % LOOP_LENGTH
        self.length = length
        self.name = name or self.default_name

    def contains(self, distance):
        """Checks if a point on the loop is inside this part."""
        return distance_between(distance, self.position) < self.length / 2

    def hopping_speed(self):
        """Finds how fast charges hop in this part (1 = same as the wire)."""
        return 1.0

    def try_to_cross(self, direction):
        """Decides if a charge can cross the gap (1 = forward, -1 = backward)."""
        return True

    def plate_charge(self):
        """Finds the charge stored on each side of the gap."""
        return 0

    def most_current(self):
        """Finds the most current this part lets through, before the push is included."""
        # A hop needs a full box then an empty box: 0.5 * 0.5 is the best you can get
        return 0.25

    def restart(self):
        """Puts the part back to how it was at the start."""

    def status(self):
        """Gives some text to show in the middle of the circuit."""
        return ""

    def draw(self, axis):
        """Draws the part on top of the wire, with its name outside the loop."""
        points = []
        for distance in np.linspace(self.position - self.length / 2,
                                    self.position + self.length / 2, 50):
            points.append(position_on_loop(distance))
        points = np.array(points)
        axis.plot(points[:, 0], points[:, 1], color=self.colour, linewidth=7)

        x, y = position_on_loop(self.position)
        if abs(y) >= LOOP_HEIGHT / 2:
            axis.text(x, y + np.sign(y) * 0.3, self.name, ha="center", va="center")
        else:
            side = np.sign(x)
            axis.text(x + side * 0.3, y, self.name, ha="center", va="center", rotation=90)


class Battery(Component):
    """Keeps its front box full and its back box empty, which drives the current."""

    colour = "green"
    default_name = "battery"
    has_gap = True

    def try_to_cross(self, direction):
        """Charges can't hop through a battery. It takes them in and gives them out itself."""
        return False


class Resistor(Component):
    """Charges hop slower in here, so they queue up before it."""

    colour = "orange"
    default_name = "resistor"

    def __init__(self, position, speed=0.3, length=1.5, name=None):
        """Sets up the resistor. A lower speed means more resistance."""
        super().__init__(position, length, name)
        if not 0.05 <= speed <= 1:
            raise ValueError("The speed of a resistor has to be between 0.05 and 1")
        self.speed = speed

    def hopping_speed(self):
        """Finds how fast charges hop in the resistor."""
        return self.speed

    def most_current(self):
        """A slower resistor lets less current through."""
        return 0.25 * self.speed


class Capacitor(Component):
    """Stores charge on two plates. It gets harder to add more as it fills up.

    When a charge lands on the first plate, it pushes one off the second plate.
    That is why there is still a current until the capacitor is full."""

    colour = "royalblue"
    default_name = "capacitor"
    has_gap = True

    def __init__(self, position, capacity=60, length=0.3, name=None):
        """Sets up an empty capacitor. Capacity is the most charges it can store."""
        super().__init__(position, length, name)
        if capacity < 1:
            raise ValueError("The capacity has to be at least 1")
        self.capacity = capacity
        self.stored = 0

    def try_to_cross(self, direction):
        """Charges up or down by one, if it can."""
        if direction == 1:
            allowed = random.random() < 1 - self.stored / self.capacity
        else:
            allowed = self.stored > 0

        if allowed:
            self.stored += direction
        return allowed

    def plate_charge(self):
        """Finds the charge on the first plate (the second plate has the opposite)."""
        return self.stored

    def most_current(self):
        """No current gets through when it is full."""
        return min(0.25, 1 - self.stored / self.capacity)

    def restart(self):
        """Empties the capacitor."""
        self.stored = 0

    def status(self):
        """Shows how full it is."""
        return self.name + ": " + str(round(100 * self.stored / self.capacity)) + "% full"


class Switch(Component):
    """Stops the current when it is open."""

    colour = "purple"
    default_name = "switch"
    has_gap = True

    def __init__(self, position, closed=True, length=0.3, name=None):
        """Sets up the switch. Closed means the current can flow."""
        super().__init__(position, length, name)
        self.closed = closed

    def press(self):
        """Opens the switch if it is closed, or closes it if it is open."""
        self.closed = not self.closed

    def try_to_cross(self, direction):
        """Charges can only cross when the switch is closed."""
        return self.closed

    def most_current(self):
        """No current gets through when it is open."""
        if self.closed:
            return 0.25
        return 0

    def status(self):
        """Shows if it is open or closed."""
        if self.closed:
            return self.name + ": closed"
        return self.name + ": open"

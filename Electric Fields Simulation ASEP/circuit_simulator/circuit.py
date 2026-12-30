# The moving charges (ASEP)

import random
import numpy as np
from components import Battery
from loop import distance_between
from settings import (BACKWARD_CHANCE, BOX_LENGTH, BOXES_PER_SEGMENT, FORWARD_CHANCE,
                      MEMORY, NUMBER_OF_BOXES)


class Circuit:
    """A loop of boxes, each holding one charge or nothing, with parts added to it."""

    def __init__(self):
        """Sets up a loop of plain wire."""
        self.box_distances = (np.arange(NUMBER_OF_BOXES) + 0.5) * BOX_LENGTH
        self.components = []
        self.gaps = {}    # Which part (if any) is in the gap after each box
        self.battery_front = None
        self.battery_back = None
        self.set_speeds()
        self.restart()

    # ---------- Building the circuit ----------

    def add(self, component):
        """Adds a part to the circuit."""
        for other in self.components:
            space = distance_between(component.position, other.position)
            if space < (component.length + other.length) / 2:
                raise ValueError("The " + component.name + " overlaps the " + other.name)
        if isinstance(component, Battery) and self.battery_front is not None:
            raise ValueError("The circuit can only have one battery")

        self.components.append(component)

        if component.has_gap:
            # The box just before the middle of the part
            box = (round(component.position / BOX_LENGTH) - 1) % NUMBER_OF_BOXES
            self.gaps[box] = component
            if isinstance(component, Battery):
                self.battery_back = box
                self.battery_front = (box + 1) % NUMBER_OF_BOXES

        self.set_speeds()
        self.restart()

    def set_speeds(self):
        """Works out the hopping speed of each box from the parts."""
        self.speeds = [1.0] * NUMBER_OF_BOXES
        for component in self.components:
            for box in range(NUMBER_OF_BOXES):
                if component.contains(self.box_distances[box]):
                    self.speeds[box] = component.hopping_speed()

    def restart(self):
        """Spreads the charges out evenly and clears the graphs."""
        self.sweeps_done = 0

        # 1 = there is a charge in the box, 0 = the box is empty
        self.boxes = []
        for box in range(NUMBER_OF_BOXES):
            self.boxes.append(box % 2)
        self.refill_battery()

        for component in self.components:
            component.restart()

        # Running averages, used for the graphs
        self.average_filled = np.full(NUMBER_OF_BOXES, 0.5)
        self.average_hops = np.zeros(NUMBER_OF_BOXES)

    # ---------- Moving the charges ----------

    def refill_battery(self):
        """Keeps the box in front of the battery full, and the box behind it empty."""
        if self.battery_front is not None:
            self.boxes[self.battery_front] = 1
            self.boxes[self.battery_back] = 0

    def try_to_hop(self, start, end, gap, direction):
        """Moves a charge if there is space for it. Says if it moved."""
        if self.boxes[end] == 1:
            return False
        if gap in self.gaps and not self.gaps[gap].try_to_cross(direction):
            return False

        self.boxes[start] = 0
        self.boxes[end] = 1
        self.refill_battery()
        return True

    def sweep(self):
        """Gives every box about one chance to move its charge."""
        hops = [0] * NUMBER_OF_BOXES

        for attempt in range(NUMBER_OF_BOXES):
            box = random.randrange(NUMBER_OF_BOXES)

            # Nothing to move if the box is empty
            if self.boxes[box] == 0:
                continue

            next_box = (box + 1) % NUMBER_OF_BOXES    # % joins the end back to the start
            previous_box = (box - 1) % NUMBER_OF_BOXES
            forward = FORWARD_CHANCE * self.speeds[box]
            backward = BACKWARD_CHANCE * self.speeds[box]
            dice = random.random()

            if dice < forward:
                if self.try_to_hop(box, next_box, box, 1):
                    hops[box] += 1
            elif dice < forward + backward:
                if self.try_to_hop(box, previous_box, previous_box, -1):
                    hops[previous_box] -= 1

        # The current inside the battery is whatever comes out of the front
        if self.battery_front is not None:
            hops[self.battery_back] = hops[self.battery_front]

        # Mixes the new result into the running averages
        self.average_filled = MEMORY * self.average_filled + (1 - MEMORY) * np.array(self.boxes)
        self.average_hops = MEMORY * self.average_hops + (1 - MEMORY) * np.array(hops)
        self.sweeps_done += 1

    # ---------- Measuring ----------

    def segment_density(self):
        """Finds how full each segment of wire is (0 = empty, 1 = full)."""
        return self.average_filled.reshape(-1, BOXES_PER_SEGMENT).mean(axis=1)

    def segment_charge(self):
        """Finds the extra charge on each segment."""
        # The wire is neutral overall, so an average segment has no extra charge
        density = self.segment_density()
        charges = (density - np.mean(density)) * BOXES_PER_SEGMENT

        # Adds the charge on any plates, to the segments on each side of the gap
        for box, component in self.gaps.items():
            first = (box - BOXES_PER_SEGMENT // 2) % NUMBER_OF_BOXES
            second = (first + BOXES_PER_SEGMENT) % NUMBER_OF_BOXES
            charges[first // BOXES_PER_SEGMENT] += component.plate_charge()
            charges[second // BOXES_PER_SEGMENT] -= component.plate_charge()

        return charges

    def segment_current(self):
        """Finds the current in each segment (hops per sweep)."""
        return self.average_hops.reshape(-1, BOXES_PER_SEGMENT).mean(axis=1)

    def expected_current(self):
        """Finds the current that ASEP theory predicts, once it has settled.
        The real one is a bit higher, because the theory is for very long resistors."""
        # The slowest part of the loop decides the current
        slowest = 0.25
        for component in self.components:
            slowest = min(slowest, component.most_current())
        return (FORWARD_CHANCE - BACKWARD_CHANCE) * slowest

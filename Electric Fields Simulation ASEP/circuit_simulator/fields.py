# The electric field, magnetic field and energy flow
# Constants like 1/(4 pi epsilon_0) are set to 1, so the sizes have no real units

import numpy as np
from loop import position_on_loop
from settings import BOXES_PER_SEGMENT, LOOP_LENGTH, NUMBER_OF_BOXES, WIRE_THICKNESS


class Fields:
    """Works out the fields made by the charges and currents in the wire."""

    def __init__(self):
        """Finds the middle of each segment, and the arrow pointing along it."""
        self.number_of_segments = NUMBER_OF_BOXES // BOXES_PER_SEGMENT
        self.segment_length = LOOP_LENGTH / self.number_of_segments
        self.distances = (np.arange(self.number_of_segments) + 0.5) * self.segment_length

        middles = []
        arrows = []
        for distance in self.distances:
            start_x, start_y = position_on_loop(distance - self.segment_length / 2)
            end_x, end_y = position_on_loop(distance + self.segment_length / 2)
            middles.append(position_on_loop(distance))
            arrows.append((end_x - start_x, end_y - start_y))
        self.middles = np.array(middles)
        self.arrows = np.array(arrows)

    def electric(self, x, y, charges):
        """Adds up the electric field and potential from every segment."""
        field_x = np.zeros_like(x)
        field_y = np.zeros_like(x)
        potential = np.zeros_like(x)

        for i in range(self.number_of_segments):
            # Arrow from the segment to the point we care about
            gap_x = x - self.middles[i, 0]
            gap_y = y - self.middles[i, 1]
            gap = np.sqrt(gap_x**2 + gap_y**2 + WIRE_THICKNESS**2)

            # Coulomb's law
            field_x += charges[i] * gap_x / gap**3
            field_y += charges[i] * gap_y / gap**3
            potential += charges[i] / gap

        return field_x, field_y, potential

    def magnetic(self, x, y, currents):
        """Adds up the magnetic field from every segment.
        It only points in or out of the screen, so one number is enough."""
        field_z = np.zeros_like(x)

        for i in range(self.number_of_segments):
            gap_x = x - self.middles[i, 0]
            gap_y = y - self.middles[i, 1]
            gap = np.sqrt(gap_x**2 + gap_y**2 + WIRE_THICKNESS**2)

            # Biot-Savart law (the bracket is the cross product)
            field_z += currents[i] * (self.arrows[i, 0] * gap_y - self.arrows[i, 1] * gap_x) / gap**3

        return field_z

    def energy_flow(self, field_x, field_y, field_z):
        """Finds which way the energy flows (E cross B)."""
        return field_y * field_z, -field_x * field_z

    def along_wire(self, charges):
        """Finds the part of the electric field that points along the wire."""
        field_x, field_y, potential = self.electric(self.middles[:, 0], self.middles[:, 1], charges)
        arrow_lengths = np.sqrt(self.arrows[:, 0]**2 + self.arrows[:, 1]**2)
        return (field_x * self.arrows[:, 0] + field_y * self.arrows[:, 1]) / arrow_lengths

# Circuit fields using ASEP
#
# Charges hop around a loop of wire, one box at a time.
# They hop slower in the resistor, so they queue up before it.
# The queue is what makes the fields.
#
# Drag the slider to change the resistor while it runs.
#
# This is a simple model: the charges get the same push everywhere, and they
# don't feel the fields they make. The battery is just where the queue ends.

import random
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button, Slider


# ---------- SETTINGS (change these and run again) ----------

NUMBER_OF_BOXES = 240        # Boxes around the loop (keep it a multiple of BOXES_PER_SEGMENT)
BOXES_PER_SEGMENT = 5        # Boxes grouped together to get one charge density
FILLED_FRACTION = 0.5        # Fraction of boxes with a charge (keep at 0.5, or the "battery" moves)

FORWARD_CHANCE = 0.9         # Chance of hopping forward in the wire
BACKWARD_CHANCE = 0.1        # Chance of hopping backward in the wire
RESISTOR_SPEED = 0.3         # Hopping speed in the resistor at the start (1 = same as the wire)
RESISTOR_LENGTH = 1.5        # Length of the resistor

LOOP_WIDTH = 4.0
LOOP_HEIGHT = 2.0
WIRE_THICKNESS = 0.12        # Stops the fields going to infinity on the wire

SWEEPS_PER_FRAME = 20        # Bigger = the simulation runs faster
MEMORY = 0.98                # Closer to 1 = smoother graphs, but slower to react

LOOP_LENGTH = 2 * (LOOP_WIDTH + LOOP_HEIGHT)


def check_settings():
    """Stops the program with a clear message if the settings can't work."""
    if NUMBER_OF_BOXES % BOXES_PER_SEGMENT != 0:
        raise ValueError("NUMBER_OF_BOXES has to be a multiple of BOXES_PER_SEGMENT")
    if FORWARD_CHANCE + BACKWARD_CHANCE > 1:
        raise ValueError("FORWARD_CHANCE + BACKWARD_CHANCE can't be more than 1")
    if RESISTOR_LENGTH > LOOP_WIDTH:
        raise ValueError("RESISTOR_LENGTH has to fit on the top side of the loop")


# ---------- THE SHAPE OF THE CIRCUIT ----------

def position_on_loop(distance):
    """Turns a distance along the wire into an (x, y) point.
    Starts at the battery (bottom middle) and goes clockwise."""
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


def is_in_resistor(distance):
    """Checks if a point on the loop is inside the resistor (top middle)."""
    return abs(distance - LOOP_LENGTH / 2) < RESISTOR_LENGTH / 2


# ---------- THE MOVING CHARGES (ASEP) ----------

class Circuit:
    """A loop of boxes, each holding one charge or nothing."""

    def __init__(self):
        """Sets up the boxes and the resistor."""
        self.box_length = LOOP_LENGTH / NUMBER_OF_BOXES
        self.box_distances = (np.arange(NUMBER_OF_BOXES) + 0.5) * self.box_length
        self.paused = False
        self.set_resistor_speed(RESISTOR_SPEED)
        self.restart()

    def restart(self):
        """Spreads the charges out evenly and clears the graphs."""
        self.sweeps_done = 0

        # 1 = there is a charge in the box, 0 = the box is empty
        self.boxes = []
        for i in range(NUMBER_OF_BOXES):
            charges_before = int(i * FILLED_FRACTION)
            charges_after = int((i + 1) * FILLED_FRACTION)
            self.boxes.append(charges_after - charges_before)

        # Running averages, used for the graphs
        self.average_filled = np.full(NUMBER_OF_BOXES, np.mean(self.boxes))
        self.average_hops = np.zeros(NUMBER_OF_BOXES)

    def set_resistor_speed(self, resistor_speed):
        """Sets the hopping speed of each box."""
        self.resistor_speed = resistor_speed
        self.speeds = []
        for distance in self.box_distances:
            if is_in_resistor(distance):
                self.speeds.append(resistor_speed)
            else:
                self.speeds.append(1.0)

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

            # Hops forward, but only if the next box is empty
            if dice < forward:
                if self.boxes[next_box] == 0:
                    self.boxes[box] = 0
                    self.boxes[next_box] = 1
                    hops[box] += 1

            # Hops backward, but only if the box behind is empty
            elif dice < forward + backward:
                if self.boxes[previous_box] == 0:
                    self.boxes[box] = 0
                    self.boxes[previous_box] = 1
                    hops[previous_box] -= 1

        # Mixes the new result into the running averages
        self.average_filled = MEMORY * self.average_filled + (1 - MEMORY) * np.array(self.boxes)
        self.average_hops = MEMORY * self.average_hops + (1 - MEMORY) * np.array(hops)
        self.sweeps_done += 1

    def segment_density(self):
        """Finds how full each segment of wire is (0 = empty, 1 = full)."""
        return self.average_filled.reshape(-1, BOXES_PER_SEGMENT).mean(axis=1)

    def segment_charge(self):
        """Finds the extra charge on each segment."""
        # The wire is neutral overall, so an average segment has no extra charge
        extra_density = self.segment_density() - np.mean(self.boxes)
        return extra_density * BOXES_PER_SEGMENT

    def segment_current(self):
        """Finds the current in each segment (hops per sweep)."""
        return self.average_hops.reshape(-1, BOXES_PER_SEGMENT).mean(axis=1)

    def expected_current(self):
        """Finds the current that ASEP theory predicts.
        The real one is a bit higher, because the theory is for a very long resistor."""
        # A hop needs a full box with an empty box next to it: filled * (1 - filled)
        filled = np.mean(self.boxes)
        most_in_wire = filled * (1 - filled)
        most_in_resistor = self.resistor_speed * 0.25    # 0.25 is the most possible (half full)

        # The slowest part of the loop decides the current
        return (FORWARD_CHANCE - BACKWARD_CHANCE) * min(most_in_wire, most_in_resistor)


# ---------- THE FIELDS ----------
# Constants like 1/(4 pi epsilon_0) are set to 1, so the sizes have no real units

def make_segments():
    """Finds the middle of each segment, and the arrow pointing along it."""
    number_of_segments = NUMBER_OF_BOXES // BOXES_PER_SEGMENT
    segment_length = LOOP_LENGTH / number_of_segments
    distances = (np.arange(number_of_segments) + 0.5) * segment_length

    middles = []
    arrows = []
    for distance in distances:
        start_x, start_y = position_on_loop(distance - segment_length / 2)
        end_x, end_y = position_on_loop(distance + segment_length / 2)
        middles.append(position_on_loop(distance))
        arrows.append((end_x - start_x, end_y - start_y))

    return distances, np.array(middles), np.array(arrows)


def electric_field(x, y, middles, charges):
    """Adds up the electric field and potential from every segment."""
    field_x = np.zeros_like(x)
    field_y = np.zeros_like(x)
    potential = np.zeros_like(x)

    for i in range(len(charges)):
        # Arrow from the segment to the point we care about
        gap_x = x - middles[i, 0]
        gap_y = y - middles[i, 1]
        gap = np.sqrt(gap_x**2 + gap_y**2 + WIRE_THICKNESS**2)

        # Coulomb's law
        field_x += charges[i] * gap_x / gap**3
        field_y += charges[i] * gap_y / gap**3
        potential += charges[i] / gap

    return field_x, field_y, potential


def magnetic_field(x, y, middles, arrows, currents):
    """Adds up the magnetic field from every segment.
    It only points in or out of the screen, so one number is enough."""
    field_z = np.zeros_like(x)

    for i in range(len(currents)):
        gap_x = x - middles[i, 0]
        gap_y = y - middles[i, 1]
        gap = np.sqrt(gap_x**2 + gap_y**2 + WIRE_THICKNESS**2)

        # Biot-Savart law (the bracket is the cross product)
        field_z += currents[i] * (arrows[i, 0] * gap_y - arrows[i, 1] * gap_x) / gap**3

    return field_z


def energy_flow(field_x, field_y, field_z):
    """Finds which way the energy flows (E cross B)."""
    return field_y * field_z, -field_x * field_z


def field_along_wire(middles, arrows, charges):
    """Finds the part of the electric field that points along the wire."""
    field_x, field_y, potential = electric_field(middles[:, 0], middles[:, 1], middles, charges)
    arrow_lengths = np.sqrt(arrows[:, 0]**2 + arrows[:, 1]**2)
    return (field_x * arrows[:, 0] + field_y * arrows[:, 1]) / arrow_lengths


def strongest_charges(distances):
    """Finds the charges for the biggest queue possible.
    Every box before the resistor is full, and every box after it is empty."""
    charges = []
    for distance in distances:
        if is_in_resistor(distance):
            charges.append(0.0)
        elif distance < LOOP_LENGTH / 2:
            charges.append(0.5 * BOXES_PER_SEGMENT)
        else:
            charges.append(-0.5 * BOXES_PER_SEGMENT)
    return np.array(charges)


def same_length(arrow_x, arrow_y):
    """Makes all the arrows the same length, so weak ones can still be seen."""
    length = np.sqrt(arrow_x**2 + arrow_y**2) + 1e-12    # Avoids dividing by 0
    return arrow_x / length, arrow_y / length


# ---------- DRAWING ----------

def draw_wire(axis, title):
    """Draws the loop, the resistor and the battery on one picture."""
    half_width = LOOP_WIDTH / 2
    half_height = LOOP_HEIGHT / 2
    corners_x = [-half_width, half_width, half_width, -half_width, -half_width]
    corners_y = [-half_height, -half_height, half_height, half_height, -half_height]

    axis.plot(corners_x, corners_y, color="grey", linewidth=2)
    axis.plot([-RESISTOR_LENGTH / 2, RESISTOR_LENGTH / 2], [half_height, half_height],
              color="orange", linewidth=7)
    axis.plot([-0.15, 0.15], [-half_height, -half_height], color="green", linewidth=7)
    axis.text(0, half_height + 0.2, "resistor", ha="center")
    axis.text(0, -half_height - 0.4, "battery", ha="center")

    axis.set_title(title)
    axis.set_aspect("equal")
    axis.set_xlim(-half_width - 0.8, half_width + 0.8)
    axis.set_ylim(-half_height - 0.8, half_height + 0.8)
    axis.set_xticks([])
    axis.set_yticks([])


def main():
    """Runs the simulation and shows it live."""
    check_settings()
    circuit = Circuit()
    distances, middles, arrows = make_segments()

    # Where each box is on the screen
    box_points = []
    for distance in circuit.box_distances:
        box_points.append(position_on_loop(distance))
    box_points = np.array(box_points)

    # Fine grid for the colours, coarse grid for the arrows
    edge_x = LOOP_WIDTH / 2 + 0.8
    edge_y = LOOP_HEIGHT / 2 + 0.8
    fine_x, fine_y = np.meshgrid(np.linspace(-edge_x, edge_x, 113), np.linspace(-edge_y, edge_y, 73))
    coarse_x, coarse_y = np.meshgrid(np.linspace(-edge_x, edge_x, 24), np.linspace(-edge_y, edge_y, 16))
    picture_edges = [-edge_x, edge_x, -edge_y, edge_y]
    blank = np.zeros_like(fine_x)

    # Colour limits stay the same the whole time, so a weak field looks weak.
    # The percentiles ignore the few brightest spots.
    big_charges = strongest_charges(distances)
    big_currents = np.full(len(distances), 0.25 * abs(FORWARD_CHANCE - BACKWARD_CHANCE))
    field_x, field_y, potential = electric_field(fine_x, fine_y, middles, big_charges)
    field_z = magnetic_field(fine_x, fine_y, middles, arrows, big_currents)
    flow_x, flow_y = energy_flow(field_x, field_y, field_z)
    potential_limit = np.percentile(np.abs(potential), 99)
    magnetic_limit = 0.5 * np.percentile(np.abs(field_z), 97)
    energy_limit = 0.3 * np.percentile(np.sqrt(flow_x**2 + flow_y**2), 97)
    along_limit = 1.2 * np.max(np.abs(field_along_wire(middles, arrows, big_charges)))

    figure, axes = plt.subplots(2, 3, figsize=(15, 8))
    charge_axis, electric_axis, magnetic_axis = axes[0]
    density_axis, along_axis, energy_axis = axes[1]

    # Picture 1: the charges
    draw_wire(charge_axis, "Moving charges (clockwise)")
    charge_dots = charge_axis.scatter([], [], s=14, color="red", zorder=3)
    time_text = charge_axis.text(0, 0, "", ha="center")

    # Picture 2: electric field
    draw_wire(electric_axis, "Electric field (arrows) and potential\nred = positive, blue = negative")
    potential_picture = electric_axis.imshow(blank, extent=picture_edges, origin="lower", cmap="RdBu_r",
                                             vmin=-potential_limit, vmax=potential_limit)
    electric_arrows = electric_axis.quiver(coarse_x, coarse_y, np.zeros_like(coarse_x),
                                           np.zeros_like(coarse_x), scale=30, width=0.004)

    # Picture 3: magnetic field
    draw_wire(magnetic_axis, "Magnetic field\npurple = into the screen, orange = out")
    magnetic_picture = magnetic_axis.imshow(blank, extent=picture_edges, origin="lower", cmap="PuOr_r",
                                             vmin=-magnetic_limit, vmax=magnetic_limit)

    # Picture 4: charge density
    density_axis.set_title("Charge density of each segment")
    density_bars = density_axis.bar(distances, circuit.segment_density(),
                                    width=distances[1] - distances[0], color="red", alpha=0.6)
    density_axis.set_ylim(0, 1)
    density_axis.set_ylabel("Fraction of boxes filled")

    # Picture 5: electric field along the wire
    along_axis.set_title("Electric field along the wire\npositive = pushes the charges forward")
    along_line, = along_axis.plot(distances, np.zeros_like(distances), color="black")
    along_axis.axhline(0, color="grey", linewidth=0.8)
    along_axis.set_ylim(-along_limit, along_limit)
    along_axis.set_ylabel("Electric field (no units)")

    for axis in [density_axis, along_axis]:
        axis.axvspan(LOOP_LENGTH / 2 - RESISTOR_LENGTH / 2, LOOP_LENGTH / 2 + RESISTOR_LENGTH / 2,
                     color="orange", alpha=0.3, label="resistor")
        axis.set_xlim(0, LOOP_LENGTH)
        axis.set_xlabel("Distance along the wire from the battery")
        axis.legend(loc="upper right")

    # Picture 6: energy flow
    draw_wire(energy_axis, "Energy flow\ndarker = more energy")
    energy_picture = energy_axis.imshow(blank, extent=picture_edges, origin="lower", cmap="Greens",
                                        vmin=0, vmax=energy_limit)
    energy_arrows = energy_axis.quiver(coarse_x, coarse_y, np.zeros_like(coarse_x),
                                       np.zeros_like(coarse_x), scale=30, width=0.004)

    # Leaves a gap at the bottom for the slider and buttons
    figure.tight_layout(rect=(0, 0.08, 1, 1))
    slider = Slider(figure.add_axes((0.2, 0.025, 0.35, 0.03)), "Resistor speed", 0.05, 1.0,
                    valinit=RESISTOR_SPEED, color="orange")
    pause_button = Button(figure.add_axes((0.65, 0.02, 0.08, 0.04)), "Pause")
    restart_button = Button(figure.add_axes((0.75, 0.02, 0.08, 0.04)), "Restart")

    def press_pause(event):
        """Pauses the charges, or starts them again."""
        circuit.paused = not circuit.paused
        if circuit.paused:
            pause_button.label.set_text("Play")
        else:
            pause_button.label.set_text("Pause")

    def press_restart(event):
        """Puts the charges back to the start (keeps the slider where it is)."""
        circuit.restart()
        circuit.paused = False
        pause_button.label.set_text("Pause")

    slider.on_changed(circuit.set_resistor_speed)
    pause_button.on_clicked(press_pause)
    restart_button.on_clicked(press_restart)

    def update(frame):
        """Moves the charges on, then redraws everything."""
        if circuit.paused:
            return

        for i in range(SWEEPS_PER_FRAME):
            circuit.sweep()

        charges = circuit.segment_charge()
        currents = circuit.segment_current()

        # Charges
        filled = np.array(circuit.boxes) == 1
        charge_dots.set_offsets(box_points[filled])
        time_text.set_text("sweeps: " + str(circuit.sweeps_done)
                           + "\ncurrent: " + str(round(np.mean(currents), 3))
                           + "\ntheory: " + str(round(circuit.expected_current(), 3)))

        # Colours
        field_x, field_y, potential = electric_field(fine_x, fine_y, middles, charges)
        field_z = magnetic_field(fine_x, fine_y, middles, arrows, currents)
        flow_x, flow_y = energy_flow(field_x, field_y, field_z)
        flow_size = np.sqrt(flow_x**2 + flow_y**2)

        potential_picture.set_data(potential)
        magnetic_picture.set_data(field_z)
        energy_picture.set_data(flow_size)

        # Arrows
        field_x, field_y, potential = electric_field(coarse_x, coarse_y, middles, charges)
        field_z = magnetic_field(coarse_x, coarse_y, middles, arrows, currents)
        flow_x, flow_y = energy_flow(field_x, field_y, field_z)
        electric_arrows.set_UVC(*same_length(field_x, field_y))
        energy_arrows.set_UVC(*same_length(flow_x, flow_y))

        # Density bars
        for bar, density in zip(density_bars, circuit.segment_density()):
            bar.set_height(density)

        # Electric field along the wire
        along_line.set_ydata(field_along_wire(middles, arrows, charges))

    # Has to be saved as a variable or the animation stops
    animation = FuncAnimation(figure, update, interval=50, cache_frame_data=False)
    plt.show()
    return animation


if __name__ == "__main__":
    main()

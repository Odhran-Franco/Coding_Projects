# Draws everything and runs the animation

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button, Slider
from components import Battery, Resistor, Switch
from fields import Fields
from loop import position_on_loop
from settings import (BACKWARD_CHANCE, BOXES_PER_SEGMENT, FORWARD_CHANCE, LOOP_HEIGHT,
                      LOOP_LENGTH, LOOP_WIDTH, SWEEPS_PER_FRAME)


def same_length(arrow_x, arrow_y):
    """Makes all the arrows the same length, so weak ones can still be seen."""
    # The small number avoids dividing by 0, and hides the arrows if there is no field
    length = np.sqrt(arrow_x**2 + arrow_y**2) + 0.001
    return arrow_x / length, arrow_y / length


class Window:
    """The window with the six pictures, the sliders and the buttons."""

    def __init__(self, circuit):
        """Sets up all the pictures."""
        has_battery = False
        for component in circuit.components:
            if isinstance(component, Battery):
                has_battery = True
        if not has_battery:
            raise ValueError("The circuit needs a battery")

        self.circuit = circuit
        self.fields = Fields()
        self.paused = False

        # Where each box is on the screen
        box_points = []
        for distance in circuit.box_distances:
            box_points.append(position_on_loop(distance))
        self.box_points = np.array(box_points)

        # Fine grid for the colours, coarse grid for the arrows
        edge_x = LOOP_WIDTH / 2 + 0.8
        edge_y = LOOP_HEIGHT / 2 + 0.8
        self.picture_edges = [-edge_x, edge_x, -edge_y, edge_y]
        self.fine_x, self.fine_y = np.meshgrid(np.linspace(-edge_x, edge_x, 113),
                                               np.linspace(-edge_y, edge_y, 73))
        self.coarse_x, self.coarse_y = np.meshgrid(np.linspace(-edge_x, edge_x, 24),
                                                   np.linspace(-edge_y, edge_y, 16))

        self.figure, axes = plt.subplots(2, 3, figsize=(15, 8))
        self.set_limits()
        self.make_field_pictures(axes[0, 0], axes[0, 1], axes[0, 2], axes[1, 2])
        self.make_graphs(axes[1, 0], axes[1, 1])
        self.make_controls()

    # ---------- Setting up ----------

    def set_limits(self):
        """Sets the colour limits. They never change, so a weak field looks weak."""
        # The biggest queue possible: half the loop is full and half is empty
        number_of_segments = self.fields.number_of_segments
        charges = np.full(number_of_segments, 0.5 * BOXES_PER_SEGMENT)
        charges[number_of_segments // 2:] *= -1
        currents = np.full(number_of_segments, 0.25 * abs(FORWARD_CHANCE - BACKWARD_CHANCE))

        field_x, field_y, potential = self.fields.electric(self.fine_x, self.fine_y, charges)
        field_z = self.fields.magnetic(self.fine_x, self.fine_y, currents)
        flow_x, flow_y = self.fields.energy_flow(field_x, field_y, field_z)

        # The percentiles ignore the few brightest spots
        self.potential_limit = np.percentile(np.abs(potential), 99)
        self.magnetic_limit = 0.5 * np.percentile(np.abs(field_z), 97)
        self.energy_limit = 0.3 * np.percentile(np.sqrt(flow_x**2 + flow_y**2), 97)
        self.along_limit = 1.2 * np.max(np.abs(self.fields.along_wire(charges)))

    def draw_circuit(self, axis, title):
        """Draws the loop and all its parts on one picture."""
        half_width = LOOP_WIDTH / 2
        half_height = LOOP_HEIGHT / 2
        corners_x = [-half_width, half_width, half_width, -half_width, -half_width]
        corners_y = [-half_height, -half_height, half_height, half_height, -half_height]
        axis.plot(corners_x, corners_y, color="grey", linewidth=2)

        for component in self.circuit.components:
            component.draw(axis)

        axis.set_title(title)
        axis.set_aspect("equal")
        axis.set_xlim(self.picture_edges[0], self.picture_edges[1])
        axis.set_ylim(self.picture_edges[2], self.picture_edges[3])
        axis.set_xticks([])
        axis.set_yticks([])

    def make_colours(self, axis, colours, lowest, highest):
        """Adds a blank colour picture, which gets filled in later."""
        return axis.imshow(np.zeros_like(self.fine_x), extent=self.picture_edges, origin="lower",
                           cmap=colours, vmin=lowest, vmax=highest)

    def make_arrows(self, axis):
        """Adds a grid of arrows, which get pointed the right way later."""
        blank = np.zeros_like(self.coarse_x)
        return axis.quiver(self.coarse_x, self.coarse_y, blank, blank, scale=30, width=0.004)

    def make_field_pictures(self, charge_axis, electric_axis, magnetic_axis, energy_axis):
        """Sets up the four pictures of the circuit."""
        self.draw_circuit(charge_axis, "Moving charges (clockwise)")
        self.charge_dots = charge_axis.scatter([], [], s=14, color="red", zorder=3)
        self.text = charge_axis.text(0, 0, "", ha="center", va="center")

        self.draw_circuit(electric_axis,
                          "Electric field (arrows) and potential\nred = positive, blue = negative")
        self.potential_picture = self.make_colours(electric_axis, "RdBu_r",
                                                   -self.potential_limit, self.potential_limit)
        self.electric_arrows = self.make_arrows(electric_axis)

        self.draw_circuit(magnetic_axis, "Magnetic field\npurple = into the screen, orange = out")
        self.magnetic_picture = self.make_colours(magnetic_axis, "PuOr_r",
                                                  -self.magnetic_limit, self.magnetic_limit)

        self.draw_circuit(energy_axis, "Energy flow\ndarker = more energy")
        self.energy_picture = self.make_colours(energy_axis, "Greens", 0, self.energy_limit)
        self.energy_arrows = self.make_arrows(energy_axis)

    def make_graphs(self, density_axis, along_axis):
        """Sets up the two graphs."""
        distances = self.fields.distances

        density_axis.set_title("Charge density of each segment")
        self.density_bars = density_axis.bar(distances, self.circuit.segment_density(),
                                             width=self.fields.segment_length, color="red", alpha=0.6)
        density_axis.set_ylim(0, 1)
        density_axis.set_ylabel("Fraction of boxes filled")

        along_axis.set_title("Electric field along the wire\npositive = pushes the charges forward")
        self.along_line, = along_axis.plot(distances, np.zeros_like(distances), color="black")
        along_axis.axhline(0, color="grey", linewidth=0.8)
        along_axis.set_ylim(-self.along_limit, self.along_limit)
        along_axis.set_ylabel("Electric field (no units)")

        for axis in [density_axis, along_axis]:
            for component in self.circuit.components:
                start = component.position - component.length / 2
                end = component.position + component.length / 2
                axis.axvspan(start, end, color=component.colour, alpha=0.3, label=component.name)
                # Draws it again one loop away, in case the part crosses the start of the loop
                axis.axvspan(start - LOOP_LENGTH, end - LOOP_LENGTH, color=component.colour, alpha=0.3)
                axis.axvspan(start + LOOP_LENGTH, end + LOOP_LENGTH, color=component.colour, alpha=0.3)
            axis.set_xlim(0, LOOP_LENGTH)
            axis.set_xlabel("Distance along the wire from the bottom middle")
            axis.legend(loc="upper right")

    def make_controls(self):
        """Adds a slider for every resistor and a button for every switch."""
        self.resistors = []
        self.switches = []
        for component in self.circuit.components:
            if isinstance(component, Resistor):
                self.resistors.append(component)
            if isinstance(component, Switch):
                self.switches.append(component)

        # Leaves a gap at the bottom that is big enough for all of them
        rows = max(1, len(self.resistors), 1 + len(self.switches))
        self.figure.tight_layout(rect=(0, 0.03 + 0.05 * rows, 1, 0.99), h_pad=3)

        self.sliders = []
        for i in range(len(self.resistors)):
            slider = Slider(self.figure.add_axes((0.2, 0.025 + 0.05 * i, 0.35, 0.03)),
                            self.resistors[i].name + " speed", 0.05, 1.0,
                            valinit=self.resistors[i].speed, color=self.resistors[i].colour)
            slider.on_changed(self.move_slider)
            self.sliders.append(slider)

        self.pause_button = Button(self.figure.add_axes((0.65, 0.02, 0.08, 0.04)), "Pause")
        self.pause_button.on_clicked(self.press_pause)
        self.restart_button = Button(self.figure.add_axes((0.75, 0.02, 0.08, 0.04)), "Restart")
        self.restart_button.on_clicked(self.press_restart)

        self.switch_buttons = []
        for i in range(len(self.switches)):
            button = Button(self.figure.add_axes((0.65, 0.07 + 0.05 * i, 0.18, 0.04)),
                            "Press " + self.switches[i].name)
            button.on_clicked(self.press_switch)
            self.switch_buttons.append(button)

    # ---------- Sliders and buttons ----------

    def move_slider(self, value):
        """Changes the resistors to match their sliders."""
        for resistor, slider in zip(self.resistors, self.sliders):
            resistor.speed = slider.val
        self.circuit.set_speeds()

    def press_pause(self, event):
        """Pauses the charges, or starts them again."""
        self.paused = not self.paused
        if self.paused:
            self.pause_button.label.set_text("Play")
        else:
            self.pause_button.label.set_text("Pause")

    def press_restart(self, event):
        """Puts the charges back to the start (keeps the sliders and switches where they are)."""
        self.circuit.restart()
        self.paused = False
        self.pause_button.label.set_text("Pause")

    def press_switch(self, event):
        """Opens or closes the switch whose button was pressed."""
        for switch, button in zip(self.switches, self.switch_buttons):
            if event.inaxes == button.ax:
                switch.press()

    # ---------- Running ----------

    def update(self, frame):
        """Moves the charges on, then redraws everything."""
        if self.paused:
            return

        for i in range(SWEEPS_PER_FRAME):
            self.circuit.sweep()

        charges = self.circuit.segment_charge()
        currents = self.circuit.segment_current()
        self.update_text(currents)

        # Charges
        filled = np.array(self.circuit.boxes) == 1
        self.charge_dots.set_offsets(self.box_points[filled])

        # Colours
        field_x, field_y, potential = self.fields.electric(self.fine_x, self.fine_y, charges)
        field_z = self.fields.magnetic(self.fine_x, self.fine_y, currents)
        flow_x, flow_y = self.fields.energy_flow(field_x, field_y, field_z)
        self.potential_picture.set_data(potential)
        self.magnetic_picture.set_data(field_z)
        self.energy_picture.set_data(np.sqrt(flow_x**2 + flow_y**2))

        # Arrows
        field_x, field_y, potential = self.fields.electric(self.coarse_x, self.coarse_y, charges)
        field_z = self.fields.magnetic(self.coarse_x, self.coarse_y, currents)
        flow_x, flow_y = self.fields.energy_flow(field_x, field_y, field_z)
        self.electric_arrows.set_UVC(*same_length(field_x, field_y))
        self.energy_arrows.set_UVC(*same_length(flow_x, flow_y))

        # Graphs
        for bar, density in zip(self.density_bars, self.circuit.segment_density()):
            bar.set_height(density)
        self.along_line.set_ydata(self.fields.along_wire(charges))

    def update_text(self, currents):
        """Updates the writing in the middle of the circuit."""
        lines = ["sweeps: " + str(self.circuit.sweeps_done),
                 "current: " + str(round(np.mean(currents), 3)),
                 "theory: " + str(round(self.circuit.expected_current(), 3))]
        for component in self.circuit.components:
            if component.status() != "":
                lines.append(component.status())
        self.text.set_text("\n".join(lines))

    def show(self):
        """Opens the window and starts the animation."""
        # Has to be saved as a variable or the animation stops
        self.animation = FuncAnimation(self.figure, self.update, interval=50, cache_frame_data=False)
        plt.show()

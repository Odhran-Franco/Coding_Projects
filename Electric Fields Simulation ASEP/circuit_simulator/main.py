# Circuit fields using ASEP
#
# RUN THIS FILE. Build your circuit here by adding parts to it.
#
# The position of a part is its distance along the wire, going clockwise:
#     0 = bottom middle,  3 = left middle,  6 = top middle,  9 = right middle
# (These change if you change the size of the loop in settings.py)

from circuit import Circuit
from components import Battery, Capacitor, Resistor, Switch
from window import Window


circuit = Circuit()
circuit.add(Battery(position=0))
circuit.add(Resistor(position=6, speed=0.3))

# Remove the # from any of these to add them:
# circuit.add(Resistor(position=9, speed=0.5, name="resistor 2"))
# circuit.add(Capacitor(position=3, capacity=60))
# circuit.add(Switch(position=10.5))

window = Window(circuit)
window.show()

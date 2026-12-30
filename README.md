# Coding Projects

I'm Odhran, a third-year astrophysics student at the University of Edinburgh. This is the Python code I've written for simulations and for my courses.

## Physics simulations

- [Electric fields](Physics_simulations/Electric%20Fields%20Simulation%20ASEP) - charges moving around a circuit, and the fields they make
- [Solar system](Physics_simulations/Solar_System_Simulation) - animates the planets, and finds their orbital periods and when they line up
- [Particle detectors](Physics_simulations/Detector_efficiency_sim) - finds the best place and angle to put a detector
- [Radioactive decay](Physics_simulations/Radiation_sim) - finds the half-life from a grid of decaying nuclei

## Coursework

- [Baseball flight](Coursework/Baseball_flight_simulation) - where a ball lands with drag, spin and wind
- [Particle peak fitting](Coursework/Particle_peak_fitting) - finds the energy of a peak in noisy data, and the error on it
- [Signal analysis](Coursework/Signal_analysis) - finds the sine waves in a noisy signal, and which window was used to smooth one
- [Interpolation](Coursework/Automatic_interpolation) - tests three methods on the data and uses the best one
- [Hydrogen energy levels](Coursework/Hydrogen_energy_levels) - solves the Schrödinger equation using a matrix
- [Projectile motion](Coursework/Projectile_motion_with_drag) - the path of a projectile with air resistance
- [Molecular volumes](Coursework/Molecular_volumes) - estimates the volume of a molecule using random points
- [Mandelbrot set](Coursework/Mandelbrot_fractal) - plots the fractal
- [Polynomials](Coursework/Polynomial_calc) - adds, differentiates and integrates polynomials

## Running the code

You need Python 3.10 or newer, with numpy, scipy and matplotlib:

```
pip install numpy scipy matplotlib
```

Run each file from inside its own folder. For the solar system, run `simulation.py`.

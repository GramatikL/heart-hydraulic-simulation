# Hydraulic Simulation of the Human Heart

*[Resumen en español más abajo](#resumen-en-español)*

The human heart modelled as a closed hydraulic circuit with pumps, valves and
tanks designed following hydraulic system standards (ISO 4413/4414). The
pressure losses are calculated for each section, the energy balance is
solved for the pump heads, and the pressure profile is simulated in Python
and compared with known physiological pressures.

Course project for Fluid Mechanics, Engineering Physics, Instituto
Tecnológico de Costa Rica (2022). Team of five. **My role:** coordinating the
development team and writing the program that simulates and validates the
pressure profile.

![Pressure profile](docs/img/pressure_profile.png)

## The model

| Heart | Hydraulic circuit |
|---|---|
| Ventricles | Pumps |
| Atria | Tanks |
| Tricuspid, pulmonary, mitral and aortic valves | 4 globe valves (V1–V4) |
| Arteries and veins | Polyethylene pipes, 5.8 mm inner diameter |
| Lungs, brain, intestines | Pipe sections whose lengths come from anatomy |
| Blood | Water at 37 °C |

![System diagram](docs/img/system_diagram.png)

**Assumptions:** the heart lies horizontally (no height terms), cardiac
output is 5.5 L/min at 80 bpm, water replaces blood, all pipes have the same
diameter, Darcy friction factor f = 0.1, and bones and muscles are left out
of the losses.

## Method

1. **Flow.** Q = 9.17×10⁻⁵ m³/s, V = 3.47 m/s, Re ≈ 2.9×10⁴ (turbulent).
2. **Losses.** Pipes with Darcy-Weisbach, h_L = f (L/D) V²/2g. Globe valves
   (K = 6) and tees (K = 20f) with the K method.
3. **Pressure scaling.** The body section has to drop the pressure from
   aortic (120 mmHg) to venous (5 mmHg). Its loss (~184 kPa) is matched to
   those 115 mmHg, and every physiological pressure is scaled by the same
   factor (~1.6 kPa per mmHg).
4. **Energy balance** between valve points, P₁ − h_L + h_A = P₂, solved for
   the head h_A each pump has to supply.
5. **Simulation.** A Python program distributes the gains and losses
   linearly along the loop and plots the pressure at each point.

The full calculation report (in Spanish) is in
[`docs/memoria_de_calculo.md`](docs/memoria_de_calculo.md).

## Results

The circuit reproduces the main feature of the heart: **the left ventricle
works against a much higher resistance than the right one**, because the
systemic circulation is much longer than the pulmonary one.

| | 2022 submission | 2026 review |
|---|---|---|
| Right ventricle | 99 kPa | 92 kPa |
| Left ventricle | 179 kPa | 233 kPa |
| Loop closes (ends at start pressure) | No (179.4 vs 192.2 kPa) | Yes |

## 2026 review

While preparing this repository I went back through the calculations. The
original work is kept unchanged in [`original/`](original/) and
[`docs/memoria_de_calculo.md`](docs/memoria_de_calculo.md). The revised
model in [`heart_model.py`](heart_model.py) reproduces the original numbers
(checked by the tests) and fixes the following:

1. **Units in the energy balance.** The pressures were divided by γ (giving
   metres of head) while the losses stayed in kPa, so the pressure terms
   added almost nothing and each pump head came out equal to its section
   loss. In consistent units, and with no pump in the body and lung
   sections, the right ventricle needs ~92 kPa and the left ~233 kPa. Total
   pump head now equals total loss around the loop.
2. **The program did not close the loop.** In the left-side function the
   step counter was not reset between the two gains, so the profile ended at
   179.4 kPa instead of returning to 192.2 kPa. That explains most of the
   6.87 % difference reported in the presentation.
3. **Friction factor.** f = 0.1 is high for smooth polyethylene. At
   Re ≈ 2.9×10⁴ the Blasius correlation gives f ≈ 0.024, which roughly halves
   the left ventricle's head. The notebook includes a sensitivity analysis.
4. **Parallel branches.** The brain and intestine losses were added as if
   in series, but in the circuit they are parallel branches, so the body
   loss is overstated. The code keeps the original approach and flags it.
5. **Smaller points.** The viscosity values are dynamic viscosity (Pa·s),
   labelled as kinematic in the report. Some kPa conversions differ by up
   to 0.5 % because intermediate values were rounded.

The qualitative conclusion holds; the magnitudes change.

## Repository layout

```
├── heart_model.py                     # revised model, all inputs in Parameters
├── notebooks/heart_simulation.ipynb   # walkthrough with charts and the review
├── original/proyecto_fluidos_original.py   # 2022 program, unchanged
├── tests/test_heart_model.py          # reproduces the 2022 report values
└── docs/
    ├── memoria_de_calculo.md          # calculation report (Spanish)
    └── img/                           # diagrams and results
```

## How to run

Requires Python 3.10 or later.

```bash
pip install -r requirements.txt
python heart_model.py                  # summary for f = 0.1 and for a smooth pipe
python original/proyecto_fluidos_original.py
pytest
jupyter notebook notebooks/heart_simulation.ipynb
```

## Team

Developed by a team of five Engineering Physics students. I coordinated the
development team and wrote the simulation program.

## References

* Çengel, Y. A. (2018). *Mecánica de fluidos* (4th ed.). McGraw-Hill.
* Fox, S. I. (2013). *Fisiología humana* (14th ed.). McGraw-Hill.
* Neutrium (2020). [Pressure loss from fittings – Excess head (K) method](https://neutrium.net/fluid-flow/pressure-loss-from-fittings-excess-head-k-method/).
* Washburn, S. & Stewart, H. (2020). [A plumber's guide to the cardiovascular system](https://journals.physiology.org/doi/full/10.1152/advan.00104.2019). *Advances in Physiology Education*.
* Bustamante, J., Barros, J., Roldán, A. & García, S. (2003). [Modelo físico del sistema cardiovascular – DYNASIM](http://www.scielo.org.co/pdf/rcca/v11n3/v11n3a3.pdf). *Revista Colombiana de Cardiología*.
* Bustamante, J. & Valbuena, J. (2003). [Biomecánica cardiocirculatoria: análisis y modelo cardiovascular](http://www.scielo.org.co/pdf/rcca/v10n5/10n5a2.pdf). *Revista Colombiana de Cardiología*.
* Heart Foundation NZ (2020). [How the heart works](https://www.heartfoundation.org.nz/your-heart/how-the-heart-works).

## License

[MIT](LICENSE)

---

## Resumen en español

Simulación del corazón humano como un sistema hidráulico cerrado (bombas,
válvulas de globo, tanques y tuberías de polietileno) diseñado con base en
las normas ISO 4413/4414. Proyecto del curso de Mecánica de Fluidos,
Ingeniería Física, Tecnológico de Costa Rica (2022), en equipo de cinco
personas. **Mi rol:** coordinación del equipo de desarrollo y programación de
la simulación y validación del perfil de presiones en Python.

Se calcularon las pérdidas por fricción (Darcy-Weisbach) y por accesorios
(método K), se escalaron las presiones fisiológicas al sistema y se resolvió
el balance de energía para obtener la presión que aporta cada bomba
(ventrículo). El resultado principal es que el ventrículo izquierdo trabaja
contra una resistencia mucho mayor que el derecho.

En 2026 revisé el trabajo para publicarlo. El código y la memoria originales
se conservan sin cambios. La versión revisada corrige la mezcla de unidades
en el balance de energía y el cierre del ciclo en el programa, y agrega un
análisis de sensibilidad al factor de fricción (ver "2026 review").

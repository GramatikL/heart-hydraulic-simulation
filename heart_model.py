"""Hydraulic model of the human heart (ISO 4413/4414 style circuit).

The heart is modelled as a closed water circuit with two pumps (the
ventricles), four globe valves (the heart valves), tanks (the atria) and
pipes for the pulmonary and systemic circulation. The script:

1. computes flow, velocity and Reynolds number from cardiac output;
2. computes pipe (Darcy-Weisbach) and fitting (K method) losses per section;
3. scales physiological pressures (mmHg) to the circuit so that the body
   section loss matches the aorta -> vena cava pressure drop;
4. solves the energy balance between valve points for the pump heads;
5. builds the pressure profile around the loop.

Every input is in ``Parameters``, so the effect of an assumption (e.g. the
friction factor) can be tested by changing one value.

    python heart_model.py
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import numpy as np

SECTIONS = ("body", "right_ventricle", "lungs", "left_ventricle")
# Valve points in loop order. v4 = aorta, v1 = vena cava / right atrium,
# v2 = pulmonary artery, v3 = pulmonary vein / left atrium.
POINTS = ("v4", "v1", "v2", "v3")


@dataclass(frozen=True)
class Parameters:
    # Physiology (average adult at rest)
    cardiac_output_l_min: float = 5.5
    heart_rate_bpm: float = 80
    temperature_c: float = 37.0
    aortic_mmhg: float = 120.0       # systolic pressure at v4
    venous_mmhg: float = 5.0         # pressure at v1 and v3

    # Fluid: water instead of blood
    density: float = 1000.0          # kg/m3
    g: float = 9.81                  # m/s2
    # Dynamic viscosity of water (Pa*s) at two temperatures, interpolated
    viscosity_table: tuple = ((35.0, 0.720e-3), (40.0, 0.653e-3))

    # Piping: polyethylene, same inner diameter everywhere
    diameter_m: float = 5.8e-3
    friction_factor: float = 0.1     # value used in the project (see README)
    # One-way lengths; every branch is counted twice (there and back)
    lengths_m: dict = field(
        default_factory=lambda: {"lungs": 0.035, "intestines": 0.40, "brain": 0.20, "muscles": 1.14}
    )
    k_globe_valve: float = 6.0
    tee_k_per_f: float = 20.0        # K of a tee = 20 * f

    # Fittings per section of the loop
    fittings: dict = field(
        default_factory=lambda: {
            "body": {"valves": 1, "tees": 2, "branches": ("intestines", "brain")},
            "right_ventricle": {"valves": 1, "tees": 1, "branches": ()},
            "lungs": {"valves": 1, "tees": 0, "branches": ("lungs",)},
            "left_ventricle": {"valves": 1, "tees": 1, "branches": ()},
        }
    )


# --- 1. Flow ------------------------------------------------------------------

def area(p: Parameters) -> float:
    return math.pi * p.diameter_m**2 / 4


def flow_rate(p: Parameters) -> float:
    """Volumetric flow in m3/s.

    Stroke volume (L/beat) x beats per second. The heart rate cancels out,
    so this equals cardiac output / 60.
    """
    stroke_volume_l = p.cardiac_output_l_min / p.heart_rate_bpm
    return stroke_volume_l * (p.heart_rate_bpm / 60) / 1000


def velocity(p: Parameters) -> float:
    return flow_rate(p) / area(p)


def viscosity(p: Parameters) -> float:
    """Dynamic viscosity at body temperature, by linear interpolation."""
    (t0, mu0), (t1, mu1) = p.viscosity_table
    return mu0 + (p.temperature_c - t0) / (t1 - t0) * (mu1 - mu0)


def reynolds(p: Parameters) -> float:
    return p.density * velocity(p) * p.diameter_m / viscosity(p)


# --- 2. Losses (kPa) ----------------------------------------------------------

def pipe_loss_kpa(p: Parameters, length_m: float) -> float:
    """Darcy-Weisbach: h_L = f (L/D) V^2/2g, converted from metres to kPa."""
    head_m = p.friction_factor * (length_m / p.diameter_m) * velocity(p) ** 2 / (2 * p.g)
    return head_m * p.density * p.g / 1000


def fitting_loss_kpa(p: Parameters, k: float) -> float:
    """K method: dP = K rho V^2 / 2, in kPa."""
    return k * p.density * velocity(p) ** 2 / 2000


def section_losses(p: Parameters) -> dict[str, float]:
    """Total loss in each section, pipes (round trip) plus fittings.

    Note: the body section adds the brain and intestine branches as if they
    were in series, as the project did. In the circuit they are parallel
    branches, so this overstates the body loss (see README).
    """
    valve = fitting_loss_kpa(p, p.k_globe_valve)
    tee = fitting_loss_kpa(p, p.tee_k_per_f * p.friction_factor)
    losses = {}
    for name, spec in p.fittings.items():
        pipes = sum(2 * pipe_loss_kpa(p, p.lengths_m[b]) for b in spec["branches"])
        losses[name] = pipes + spec["valves"] * valve + spec["tees"] * tee
    return losses


# --- 3. Pressure scaling --------------------------------------------------------

def kpa_per_mmhg(p: Parameters) -> float:
    """Scale that maps physiological pressures onto the circuit.

    The body section has to drop the pressure from aortic to venous, so its
    loss is set equal to (aortic - venous) mmHg. With 184.2 kPa over 115 mmHg
    that is ~1.6 kPa per mmHg, about 12 times the real 0.133 kPa/mmHg: the
    circuit runs at higher pressures than the body.
    """
    return section_losses(p)["body"] / (p.aortic_mmhg - p.venous_mmhg)


def adapted_pressures(p: Parameters, mmhg_values=(120, 80, 25, 23, 20, 10, 8, 6, 5, 3)) -> list[tuple]:
    """Table of (mmHg, fraction of systolic, kPa in the circuit)."""
    scale = kpa_per_mmhg(p)
    return [(v, v / p.aortic_mmhg, v * scale) for v in mmhg_values]


# --- 4. Energy balance ------------------------------------------------------------
# Between two points with equal velocity and height:
#     P1 - h_L + h_A = P2      (all in kPa)

def pump_heads(p: Parameters) -> dict[str, float]:
    """Pressures at each valve point and pump heads, in consistent units.

    v4 and v1 are fixed by the aortic and venous pressures, and v3 by the
    venous pressure. The body and lung sections have no pump, so v2 follows
    from the lung loss. Each ventricle then supplies what is needed to go
    from its inlet to its outlet pressure plus its section loss. Around the
    closed loop, total pump head equals total loss.
    """
    losses = section_losses(p)
    scale = kpa_per_mmhg(p)
    P = {"v4": p.aortic_mmhg * scale, "v1": p.venous_mmhg * scale, "v3": p.venous_mmhg * scale}
    P["v2"] = P["v3"] + losses["lungs"]
    return {
        "pressures": P,
        "right_ventricle": P["v2"] - P["v1"] + losses["right_ventricle"],
        "left_ventricle": P["v4"] - P["v3"] + losses["left_ventricle"],
        "body_balance": P["v4"] - losses["body"] - P["v1"],  # ~0 by construction
    }


def pump_heads_as_submitted(p: Parameters, pressures_kpa: dict[str, float]) -> dict[str, float]:
    """Reproduces equations (1)-(4) of the 2022 calculation report.

    There the pressure terms were divided by gamma (giving metres of head)
    while the losses stayed in kPa, so the pressure difference contributes
    almost nothing and each h_A comes out equal to its section loss.
    Kept only to show the difference; use ``pump_heads`` instead.
    """
    gamma = p.density * p.g
    losses = section_losses(p)
    order = [("v4", "v1", "body"), ("v1", "v2", "right_ventricle"),
             ("v2", "v3", "lungs"), ("v3", "v4", "left_ventricle")]
    return {sec: (pressures_kpa[b] - pressures_kpa[a]) / gamma + losses[sec] for a, b, sec in order}


# --- 5. Pressure profile ------------------------------------------------------------

def pressure_profile(p: Parameters, points_per_section: int = 20) -> tuple[np.ndarray, np.ndarray, list]:
    """Pressure along the loop, starting and ending at the aorta (v4).

    Inside each section the pressure is interpolated linearly between the
    valve points, the same approximation as the original program. In the
    ventricle sections the net change (pump gain minus losses) is drawn.
    Returns positions (0-4, one unit per section), pressures and the
    section boundaries for labelling.
    """
    P = pump_heads(p)["pressures"]
    nodes = [P[k] for k in ("v4", "v1", "v2", "v3", "v4")]
    x, y = [], []
    for i in range(4):
        xs = np.linspace(i, i + 1, points_per_section, endpoint=(i == 3))
        x.append(xs)
        y.append(np.interp(xs, [i, i + 1], nodes[i : i + 2]))
    return np.concatenate(x), np.concatenate(y), ["v4", "v1", "v2", "v3", "v4"]


# --- Report ----------------------------------------------------------------------------

def summary(p: Parameters = Parameters()) -> str:
    L = section_losses(p)
    H = pump_heads(p)
    lines = [
        f"Flow rate        Q  = {flow_rate(p) * 1e6:8.2f} mL/s",
        f"Velocity         V  = {velocity(p):8.3f} m/s",
        f"Reynolds number  Re = {reynolds(p):8.0f} (turbulent)",
        f"Scale               = {kpa_per_mmhg(p):8.3f} kPa per mmHg",
        "",
        "Section losses (kPa)",
        *[f"  {k:<16}{v:8.2f}" for k, v in L.items()],
        f"  {'total':<16}{sum(L.values()):8.2f}",
        "",
        "Pressures at valve points (kPa)",
        *[f"  {k:<16}{H['pressures'][k]:8.2f}" for k in POINTS],
        "",
        "Pump heads (kPa)",
        f"  {'right ventricle':<16}{H['right_ventricle']:8.2f}",
        f"  {'left ventricle':<16}{H['left_ventricle']:8.2f}",
        f"  {'ratio LV/RV':<16}{H['left_ventricle'] / H['right_ventricle']:8.2f}",
        f"  loop check: pumps - losses = {H['right_ventricle'] + H['left_ventricle'] - sum(L.values()):.2e}",
    ]
    return "\n".join(lines)


def smooth_pipe_friction(p: Parameters) -> float:
    """Blasius friction factor for smooth pipes (4e3 < Re < 1e5)."""
    return 0.316 / reynolds(p) ** 0.25


if __name__ == "__main__":
    base = Parameters()
    print("== As in the project (f = 0.1) ==")
    print(summary(base))
    f_smooth = smooth_pipe_friction(base)
    print(f"\n== Smooth polyethylene pipe (Blasius f = {f_smooth:.4f}) ==")
    print(summary(replace(base, friction_factor=f_smooth)))

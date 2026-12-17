"""Simulate a pack through a current profile."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .cells import Cell
from .pack import PackGeometry, max_stable_dt, step


@dataclass
class Result:
    """Simulation output. Arrays have one entry per time step."""

    time: np.ndarray        # s
    t_max: np.ndarray       # hottest cell, degC
    t_mean: np.ndarray      # mean cell temperature, degC
    soc: np.ndarray         # state of charge, 0..1
    final_T: np.ndarray     # cell temperatures at the end, (rows, cols)

    @property
    def peak(self) -> float:
        return float(self.t_max.max())


def simulate(cell: Cell, current: np.ndarray, dt: float, *,
             geom: PackGeometry | None = None, h: float | np.ndarray = 25.0,
             t_air: float | np.ndarray = 25.0, t_start: float | None = None,
             soc_start: float = 1.0, soh: float = 1.0,
             usable_fraction: float = 1.0) -> Result:
    """Run the pack through a per-cell current profile.

    Args:
        cell: Cell parameters.
        current: Current per cell at each step, A. Positive discharges, negative charges.
        dt: Time step, s.
        geom: Pack geometry (default 6 x 6 grid of 21700 cells).
        h: Heat-transfer coefficient, scalar or one value per step, W/(m^2 K).
        t_air: Air temperature, scalar or one value per step, degC.
        t_start: Initial cell temperature (default: first air temperature).
        soc_start: Initial state of charge.
        soh: State of health (1.0 new, 0.8 end of life); scales capacity and resistance.
        usable_fraction: Share of minimum capacity that is usable (derating).
    """
    geom = geom or PackGeometry()
    current = np.asarray(current, float)
    n = len(current)
    h = np.broadcast_to(np.asarray(h, float), (n,))
    t_air = np.broadcast_to(np.asarray(t_air, float), (n,))
    if dt > max_stable_dt(cell, geom, float(h.max())):
        raise ValueError("time step too large for a stable explicit solution")

    R = cell.resistance_at(soh)
    cap = cell.capacity_min * usable_fraction * soh
    T = np.full((geom.rows, geom.cols), t_air[0] if t_start is None else t_start, float)
    soc = soc_start
    tmax = np.empty(n); tmean = np.empty(n); socs = np.empty(n)
    for k in range(n):
        T = step(T, current[k], cell, geom, h[k], t_air[k], dt, resistance=R)
        soc = min(1.0, soc - current[k] * dt / 3600 / cap)
        tmax[k] = T.max(); tmean[k] = T.mean(); socs[k] = soc
    return Result(np.arange(1, n + 1) * dt, tmax, tmean, socs, T)


def profile(*segments: tuple[float, float], dt: float) -> np.ndarray:
    """Build a current profile from (duration s, current A) segments."""
    return np.concatenate([np.full(int(round(d / dt)), i, float) for d, i in segments])

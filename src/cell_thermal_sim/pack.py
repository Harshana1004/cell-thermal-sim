"""Lumped thermal model of a rectangular grid of cylindrical cells.

Each cell obeys

    m c dT/dt = I^2 R - h A (T - T_air) - sum_neighbours G (T - T_neighbour)

where A is the cell's area open to the air: its end caps, plus one side area
for every pack edge it sits on.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .cells import Cell


@dataclass(frozen=True)
class PackGeometry:
    """Layout and heat-transfer areas of a pack.

    Attributes:
        rows, cols: Cells along each side of the grid.
        side_area: Side area of one cell exposed to air per open pack edge, m^2.
            Default suits a 21700 cell.
        end_area: End-cap area of one cell, always open to air, m^2.
        conductance: Heat link between two touching cells, W/K.
    """

    rows: int = 6
    cols: int = 6
    side_area: float = 11.5e-4
    end_area: float = 6.9e-4
    conductance: float = 0.10

    @property
    def n_cells(self) -> int:
        return self.rows * self.cols

    def exposed_area(self) -> np.ndarray:
        """Area of each cell open to the air, m^2 (corners > edges > interior)."""
        i = np.arange(self.rows)[:, None]
        j = np.arange(self.cols)[None, :]
        edges = ((i == 0).astype(int) + (i == self.rows - 1) +
                 (j == 0) + (j == self.cols - 1))
        return edges * self.side_area + self.end_area


def neighbour_sum(T: np.ndarray) -> np.ndarray:
    """Sum over the 4-neighbours of (T_neighbour - T), zero flux at the pack edge."""
    lap = np.zeros_like(T)
    lap[1:, :] += T[:-1, :] - T[1:, :]
    lap[:-1, :] += T[1:, :] - T[:-1, :]
    lap[:, 1:] += T[:, :-1] - T[:, 1:]
    lap[:, :-1] += T[:, 1:] - T[:, :-1]
    return lap


def step(T: np.ndarray, current: float, cell: Cell, geom: PackGeometry,
         h: float, t_air: float, dt: float, resistance: float | None = None) -> np.ndarray:
    """Advance cell temperatures by one explicit Euler step of ``dt`` seconds.

    Args:
        T: Cell temperatures, shape (rows, cols), degC.
        current: Current through each cell, A (sign does not matter).
        cell: Cell parameters.
        geom: Pack geometry.
        h: Air-side heat-transfer coefficient, W/(m^2 K).
        t_air: Air temperature, degC.
        dt: Time step, s.
        resistance: Cell resistance override, ohm (e.g. for an aged cell).
    """
    R = cell.resistance if resistance is None else resistance
    heat = current ** 2 * R
    loss = h * geom.exposed_area() * (T - t_air)
    return T + dt * (heat + geom.conductance * neighbour_sum(T) - loss) / cell.thermal_mass


def max_stable_dt(cell: Cell, geom: PackGeometry, h: float) -> float:
    """Largest explicit-Euler time step that stays stable, s."""
    k = h * geom.exposed_area().max() + 4 * geom.conductance
    return 2 * cell.thermal_mass / k

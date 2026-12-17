"""Cell parameters and datasheet-based cycle life."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass(frozen=True)
class Cell:
    """Electrical, thermal and cycle-life parameters of one cell.

    Attributes:
        name: Cell model name.
        capacity_min: Minimum rated capacity, Ah.
        voltage: Nominal voltage, V.
        mass: Cell mass, kg.
        resistance: DC internal resistance of a new cell, ohm.
        capacity_nominal: Capacity used to express C-rates, Ah.
        heat_capacity: Specific heat capacity, J/(kg K).
        cycles_to_80: Fixed cycles to 80 % capacity, if the datasheet gives one number.
        retention_500: (discharge current A, capacity retained after 500 cycles) pairs,
            used when the datasheet gives retention at several currents instead.
    """

    name: str
    capacity_min: float
    voltage: float
    mass: float
    resistance: float
    capacity_nominal: float
    heat_capacity: float = 978.0
    cycles_to_80: float | None = None
    retention_500: tuple[tuple[float, float], ...] = field(default_factory=tuple)

    @property
    def thermal_mass(self) -> float:
        """Joules needed to warm the cell by 1 K."""
        return self.mass * self.heat_capacity

    def c_rate(self, current: float) -> float:
        """Current in A expressed as a C-rate."""
        return current / self.capacity_nominal

    def resistance_at(self, soh: float, growth_at_80: float = 0.32) -> float:
        """Resistance at state of health ``soh`` (1.0 new, 0.8 end of life).

        Resistance grows linearly with capacity fade, reaching
        ``1 + growth_at_80`` times the new value at 80 % health.
        """
        return self.resistance * (1 + growth_at_80 * (1 - soh) / 0.2)

    def cycle_life(self, current: float) -> float:
        """Cycles to 80 % capacity at a discharge current per cell (A), at 25 degC."""
        if self.cycles_to_80 is not None:
            return self.cycles_to_80
        if not self.retention_500:
            raise ValueError(f"{self.name} has no cycle-life data")
        xs, ys = zip(*self.retention_500)
        retained = float(np.interp(current, xs, ys))
        # straight-line fade: 20 % loss reached at 500 * 0.2 / (1 - retained) cycles
        return 0.2 * 500 / (1 - retained)


#: Built-in 21700 cells. Values are from the manufacturers' datasheets; check
#: them against the current datasheet before relying on them.
CELLS: dict[str, Cell] = {
    "JP50P1": Cell("JP50P1", capacity_min=4.90, voltage=3.58, mass=0.072,
                   resistance=8.0e-3, capacity_nominal=5.0, cycles_to_80=300.0),
    "P50B": Cell("Molicel INR-21700-P50B", capacity_min=4.85, voltage=3.60, mass=0.071,
                 resistance=12.8e-3, capacity_nominal=5.0,
                 retention_500=((5, 0.80), (10, 0.75), (20, 0.70))),
    "P45B": Cell("Molicel INR-21700-P45B", capacity_min=4.35, voltage=3.60, mass=0.070,
                 resistance=15.0e-3, capacity_nominal=4.5,
                 retention_500=((4.5, 0.80), (10, 0.75), (20, 0.70))),
}


def get_cell(key: str) -> Cell:
    """Look up a built-in cell by key (case-insensitive)."""
    for k, c in CELLS.items():
        if k.lower() == key.lower():
            return c
    raise KeyError(f"unknown cell {key!r}; known: {', '.join(CELLS)}")

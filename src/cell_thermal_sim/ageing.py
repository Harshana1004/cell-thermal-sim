"""Temperature-dependent cycle life."""
from __future__ import annotations

from .cells import Cell


def arrhenius_factor(t_mean: float, q10: float = 1.74, t_ref: float = 25.0) -> float:
    """How many times faster the cell ages at ``t_mean`` than at ``t_ref``.

    ``q10`` is the ageing speed-up for every 10 K rise.
    """
    return q10 ** ((t_mean - t_ref) / 10)


def cycle_life(cell: Cell, current: float, t_mean: float, q10: float = 1.74) -> float:
    """Cycles to 80 % capacity at a discharge current per cell and mean cell temperature."""
    return cell.cycle_life(current) / arrhenius_factor(t_mean, q10)


def life_days(cell: Cell, current: float, t_mean: float, cycles_per_day: float,
              q10: float = 1.74) -> float:
    """Days until a cell reaches 80 % capacity."""
    return cycle_life(cell, current, t_mean, q10) / cycles_per_day

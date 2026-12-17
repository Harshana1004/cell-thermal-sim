# cell-thermal-sim

A small, fast thermal and wear model for packs of cylindrical lithium-ion cells
(21700 by default). It tracks the temperature of every cell in a rectangular
pack through any charge and discharge profile, and estimates cycle life from
the mean cell temperature.

It was first built to compare charging strategies for battery packs in
docked drones, where heat during fast charging limits how soon a pack can fly again.

## Install

```bash
pip install git+https://github.com/<you>/cell-thermal-sim
```

## Quick start

```python
from cell_thermal_sim import get_cell, profile, simulate

cell = get_cell("JP50P1")
current = profile((600, 12.0), (3 * 3600, -1.5), dt=10)   # discharge, then charge
r = simulate(cell, current, dt=10, t_air=32.0, soh=0.8)
print(r.peak)          # hottest any cell got, degC
```

## The model

Each cell is one lumped thermal mass:

    m c dT/dt = I²R − h A (T − T_air) − Σ G (T − T_neighbour)

- **I²R**: Joule heating, with resistance rising as the cell ages (×1.32 at 80 % health by default).
- **h A (T − T_air)**: convection to air through the end caps and any side on the pack edge,
  so corner cells cool best and centre cells run hottest.
- **G**: conduction between touching cells.

Cycle life comes from the datasheet (a fixed cycles-to-80 % figure, or capacity retention
at several currents), scaled by a Q10 rule: ageing speeds up 1.74× for every 10 K
above 25 °C by default.

## Limitations

- Lumped cells: no temperature gradient inside a cell.
- Entropic (reversible) heat is ignored.
- `G`, `h` and the Q10 factor are estimates; fit them to your own measurements.
- The built-in cell values are from datasheets. Check them before relying on them.

## Contributing

See [ROADMAP.md](ROADMAP.md). Run the tests with `pip install -e .[dev] && pytest`.

## License

MIT

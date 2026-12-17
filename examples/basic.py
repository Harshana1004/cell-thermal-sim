"""10-minute discharge at 12 A per cell, then a 1.5 A charge, in 32 degC air."""
from cell_thermal_sim import get_cell, profile, simulate

cell = get_cell("JP50P1")
dt = 10.0
current = profile((600, 12.0), (3 * 3600, -1.5), dt=dt)
r = simulate(cell, current, dt, t_air=32.0, soh=0.8, usable_fraction=0.855)
print(f"peak cell temperature {r.peak:.1f} degC, final SOC {r.soc[-1]:.2f}")

import numpy as np
import pytest

from cell_thermal_sim import (CELLS, Cell, PackGeometry, arrhenius_factor, cycle_life,
                              get_cell, profile, simulate, step)

CELL = CELLS["JP50P1"]


def test_no_current_stays_at_air_temperature():
    r = simulate(CELL, np.zeros(100), dt=10, t_air=30.0)
    assert np.allclose(r.final_T, 30.0)


def test_single_cell_reaches_analytic_steady_state():
    geom = PackGeometry(rows=1, cols=1)
    I, h, t_air = 10.0, 25.0, 25.0
    expected = t_air + I ** 2 * CELL.resistance / (h * geom.exposed_area()[0, 0])
    r = simulate(CELL, np.full(20000, I), dt=5, geom=geom, h=h, t_air=t_air, soc_start=1e9)
    assert r.final_T[0, 0] == pytest.approx(expected, rel=1e-3)


def test_grid_is_symmetric_and_centre_is_hottest():
    r = simulate(CELL, np.full(360, 12.0), dt=10, soc_start=1e9)
    T = r.final_T
    assert np.allclose(T, T[::-1, :]) and np.allclose(T, T[:, ::-1]) and np.allclose(T, T.T)
    assert T.max() == T[2:4, 2:4].max() and T.min() == T[0, 0]


def test_conduction_conserves_energy_without_air_cooling():
    geom = PackGeometry(rows=3, cols=4)
    T = np.random.default_rng(0).uniform(20, 40, (3, 4))
    T2 = step(T, 0.0, CELL, geom, h=0.0, t_air=25.0, dt=1.0)
    assert T2.sum() == pytest.approx(T.sum())


def test_soc_and_profile():
    p = profile((600, 10.0), (600, 0.0), dt=10)
    assert len(p) == 120
    r = simulate(CELL, p, dt=10)
    assert r.soc[-1] == pytest.approx(1 - 10 * 600 / 3600 / CELL.capacity_min)


def test_unstable_step_rejected():
    with pytest.raises(ValueError):
        simulate(CELL, np.zeros(3), dt=1e4)


def test_ageing():
    assert arrhenius_factor(25.0) == 1.0
    assert arrhenius_factor(35.0) == pytest.approx(1.74)
    assert cycle_life(CELL, 10.0, 25.0) == 300.0
    # Molicel retention 0.75 at 10 A -> 0.2*500/0.25 = 400 cycles
    assert get_cell("p50b").cycle_life(10.0) == pytest.approx(400.0)


def test_resistance_growth():
    assert CELL.resistance_at(0.8) == pytest.approx(CELL.resistance * 1.32)


def test_cell_without_life_data():
    with pytest.raises(ValueError):
        Cell("x", 1, 3.6, 0.05, 0.01, 1).cycle_life(1.0)

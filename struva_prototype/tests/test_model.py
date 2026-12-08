"""Run from repo root: PYTHONPATH=src uv run python tests/test_model.py"""
import numpy as np
from struva.model import PositionExperiment, G

m = PositionExperiment()
for i in range(501):
    m.update(f'{i*10000},0,0,1,0,0,0')
assert m.ready and np.allclose(m.r, 0)
for i in range(501, 601):
    m.update(f'{i*10000},{1/G},0,1,0,0,0')
assert abs(m.r[0]-0.5) < 0.012, m.r
print('1 s at 1 m/s²:', m.r)

m = PositionExperiment()
for i in range(501):
    m.update(f'{i*10000},0.6,0,0.8,0,0,0')
assert np.linalg.norm(m.r) < 1e-9

m = PositionExperiment()
for i in range(201):
    m.update(f'{i*10000},0,0,1,0,0,0')
for i in range(1, 101):
    theta = np.pi/2*(i-0.5)/100
    m.update(f'{(200+i)*10000},{-np.sin(theta)},0,{np.cos(theta)},0,90,0')
assert np.linalg.norm(m.r) < 0.05
print('All synthetic model tests passed')

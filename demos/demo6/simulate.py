"""
Demo 6: Two footsteps (脚步声*2) sources in a 3D room.
Two different walkers at different positions, >= 2m apart.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common import run_demo

run_demo("demo6", [
    {"type": "footsteps", "position": [1.0, 2.5, 1.5]},
    {"type": "footsteps", "position": [5.0, 2.5, 1.5]},
])

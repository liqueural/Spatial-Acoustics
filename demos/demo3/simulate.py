"""
Demo 3: Single footsteps (脚步声) source in a 3D room.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common import run_demo

run_demo("demo3", [
    {"type": "footsteps", "position": [4.5, 1.5, 1.7]},
])

"""
Demo 4: Two speech (谈话声*2) sources in a 3D room.
Two different speakers at different positions, >= 2m apart.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common import run_demo

run_demo("demo4", [
    {"type": "speech", "position": [1.0, 1.5, 1.5]},
    {"type": "speech", "position": [4.5, 3.5, 1.5]},
])

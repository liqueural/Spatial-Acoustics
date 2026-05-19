"""
Demo 9: Two sources — keyboard typing (键盘敲击声) + footsteps (脚步声).
Mixed source types in a 3D room, >= 2m apart.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common import run_demo

run_demo("demo9", [
    {"type": "keyboard",  "position": [1.5, 1.0, 1.2]},
    {"type": "footsteps", "position": [4.5, 4.0, 1.5]},
])

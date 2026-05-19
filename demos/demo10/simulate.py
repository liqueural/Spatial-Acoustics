"""
Demo 10: Three sources — speech (谈话声) + keyboard typing (键盘敲击声) + footsteps (脚步声).
All three different source types in a 3D room, pairwise distance >= 2m.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common import run_demo

run_demo("demo10", [
    {"type": "speech",    "position": [1.0, 1.0, 1.5]},
    {"type": "keyboard",  "position": [4.0, 1.0, 1.5]},
    {"type": "footsteps", "position": [2.5, 4.0, 1.5]},
])

"""
Demo 7: Two sources — speech (谈话声) + keyboard typing (键盘敲击声).
Mixed source types in a 3D room, >= 2m apart.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common import run_demo

run_demo("demo7", [
    {"type": "speech",   "position": [1.0, 1.5, 1.5]},
    {"type": "keyboard", "position": [4.5, 3.5, 1.5]},
])

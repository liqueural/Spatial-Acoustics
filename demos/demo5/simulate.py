"""
Demo 5: Two keyboard typing (键盘敲击声*2) sources in a 3D room.
Two different typists at different positions, >= 2m apart.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common import run_demo

run_demo("demo5", [
    {"type": "keyboard", "position": [1.5, 1.0, 1.2]},
    {"type": "keyboard", "position": [4.0, 4.0, 1.8]},
])

"""
Demo 2: Single keyboard typing (键盘敲击声) source in a 3D room.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common import run_demo

run_demo("demo2", [
    {"type": "keyboard", "position": [2.0, 3.5, 1.2]},
])

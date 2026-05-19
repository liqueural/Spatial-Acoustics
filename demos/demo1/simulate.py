"""
Demo 1: Single speech (谈话声) source in a 3D room.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from common import run_demo

run_demo("demo1", [
    {"type": "speech", "position": [1.5, 1.0, 1.5]},
])

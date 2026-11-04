"""import shim: pipeline/poet_disjoint_slice.py keeps its paths relative to the repo root"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.chdir(os.path.join(os.path.dirname(__file__), "..", ".."))
from poet_disjoint_slice import keyer   # noqa: E402,F401

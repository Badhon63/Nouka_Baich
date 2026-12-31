"""Launcher: `python game.py` ekhon notun main.py-ke-i chalay (shob code main.py-te)."""
import os
import runpy

runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "main.py"), run_name="__main__")
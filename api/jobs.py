import os, sys

# Make the repo root importable so `jobfeed` resolves inside the function bundle.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jobfeed.server import Handler as handler  # noqa: E402,F401

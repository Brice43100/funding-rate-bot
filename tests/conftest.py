# tests/conftest.py - Configuration for pytest
import sys
import os

# Add src directory to Python path so tests can import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
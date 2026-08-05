#!/usr/bin/env python3
"""Lets you run the package directly:  python3 employer_targeting_engine [cmd ...]
Equivalent to:  python3 employer_targeting_engine/cli.py [cmd ...]"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import cli

cli.main()

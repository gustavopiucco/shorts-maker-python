#!/usr/bin/env python3
"""CLI entrypoint for the modular shorts processing pipeline."""

import sys

from shorts_pipeline.cli import main

if __name__ == "__main__":
    sys.exit(main())

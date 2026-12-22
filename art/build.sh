#!/bin/bash
# Draws every picture again. Needs Python with numpy, scipy and Pillow.
cd "$(dirname "$0")" && export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 && exec "${PY:-$HOME/.local/share/kts-venv/bin/python}" build.py

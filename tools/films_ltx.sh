#!/bin/bash
# Renders the film shots of tools/make_films.py (work/film/ltx_tasks.json) with LTX-2.3 in the Text2Video pipeline
# (WSL: ~/Projekte/Text2Video), one batch, one model load. Run it through tools/gpu_queue.py.
here="$(cd "$(dirname "$0")/.." && pwd)"
cd ~/Projekte/Text2Video || exit 1
nice -n 10 venv/bin/python -c "
import json, loop_generator as lg
lg.run_ltx_batch(lg.find_conda(), json.load(open('$here/work/film/ltx_tasks.json')))
"

"""The night's GPU work for part two, one step after the other, each through tools/gpu_queue.py (it holds the GPU flag
only while a step runs). Logs: work/night_<step>.log.

    python tools/night_gpu.py portraits music layers      (or voices, after the story texts)
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402

NEW_FIGURES = ["tarrant", "karr", "varga", "meridian"]
STEPS = {
    "portraits": [paths.audiogen_python(), "tools/make_portraits.py", "--only"] + NEW_FIGURES,
    "music": [paths.audiogen_python(), "tools/make_music.py"],
    "layers": [paths.audiogen_python(), "tools/make_layers.py"],
    "voices": [paths.voicelab_python(), "tools/make_voices.py"],
}

for step in sys.argv[1:]:
    log = os.path.join(ROOT, "work", "night_%s.log" % step)
    os.makedirs(os.path.dirname(log), exist_ok=True)
    with open(log, "w", encoding="utf-8") as f:
        env = dict(os.environ, PYTHONNOUSERSITE="1")
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "gpu_queue.py")] + STEPS[step], cwd=ROOT, stdout=f,
                           stderr=subprocess.STDOUT, env=env)
    print("%s: exit %d (%s)" % (step, r.returncode, log), flush=True)

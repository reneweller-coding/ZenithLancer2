"""Makes part two's two films (docs/STORY.md "The films"): the intro and the ending, each a row of five-second shots.

    frames   a key frame per shot with FLUX.2 [klein] (the AudioGenerator's Python, on the GPU) -> work/film/<film>_<n>.png
             (two takes each; tools/films_pick.json chooses, else take 0)
    tasks    the LTX-2.3 tasks for the Text2Video pipeline in WSL (image to video, a silent sound track) ->
             work/film/ltx_tasks.json; run them there with tools/films_ltx.sh (on the GPU)
    cut      the clips joined with short fades, the film's music under them, a title card, then AV1 (SVT-AV1) in IVF
             and the sound as OGG Vorbis -> assets/film/<film>.ivf and <film>.ogg (the game plays them, src/Film.cpp)

    <AudioGenerator>\\venv\\Scripts\\python.exe tools\\make_films.py frames
    python tools/make_films.py tasks
    python tools/make_films.py cut
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, "work", "film")
OUT = os.path.join(ROOT, "assets", "film")
W, H, FPS, SECS = 1216, 704, 25, 5.0
STYLE = ("cinematic science fiction film still, epic space art, volumetric light, deep blacks, subtle film grain, "
         "highly detailed, no text, no letters, no logos, no people")
SHOTS = {
    "intro": [
        ("Glittering golden crystal dust drifting slowly through dark space past a huge banded amber gas giant, tiny "
         "distant sun", "the golden dust drifts slowly away from the camera"),
        ("A field of icy comets at the cold dark edge of a solar system, a faint stream of golden glittering dust "
         "flowing between them, the sun only a bright star far away", "slow push forward between the comets"),
        ("A lonely small space relay station built on an icy comet, antenna masts with blinking warm lights, frost, "
         "starfield behind", "the station's lights flicker and go out one by one"),
        ("Close view of an antenna mast on an icy station being overgrown by black glass crystals like frost, the "
         "glass swallows the light, faint cyan glow in the cracks", "the black glass slowly creeps up the mast"),
        ("A colossal ancient ring gate in deep space, thousands of kilometres wide, dark metal with faint engravings, "
         "dormant, comet dust around it", "a dull red glow slowly awakens inside the ring"),
        ("A river of black glass shards pouring out of a giant ring gate into space, dull red light behind them, "
         "swarming like birds", "the swarm of shards streams towards the camera"),
        ("A small white space fighter with an orange stripe and blue engine glow flying fast towards a giant ring gate "
         "glowing red, seen from behind", "the fighter accelerates towards the gate"),
        ("A dim dark red brown dwarf star seen through a giant ring gate, its storm bands glowing faintly like embers, "
         "a dark rocky planet in front of it", "slow push into the ring towards the red dwarf"),
    ],
    "ending": [
        ("A white stone moon with terraces and towers of white marble, a violet light glowing at its heart, seen from "
         "orbit, a dark red dwarf star behind", "the violet light at the moon's heart slowly fades"),
        ("Black glass crystals slowly turning clear and luminous like ice melting into light, warm golden light "
         "shining through them", "the crystals brighten and turn transparent"),
        ("A twilight city of amber lights on the line between day and night on a planet, rooftops, a dark red sun low "
         "on the horizon, small silhouettes of people on the rooftops looking up", "gentle slow pan across the city"),
        ("A small fleet of starships and a big round flying bazaar ship leaving a dark red dwarf star system, engines "
         "glowing blue", "the ships move away towards a distant ring gate"),
        ("A small white space fighter with an orange stripe flying through a giant ring gate towards a bright "
         "blue-white sun on the other side", "the fighter flies into the light"),
        ("Sunrise over a blue ocean world seen from orbit, the curve of the planet glowing, a thin golden ring of "
         "crystal dust in the sky", "the sun rises slowly over the planet's edge"),
    ],
}
MUSIC = {"intro": "story", "ending": "ending"}
TITLE = {"intro": "ZENITH LANCER II", "ending": ""}
SUBTITLE = {"intro": "NADIR", "ending": ""}


def frames():
    import torch
    from diffusers import Flux2KleinPipeline
    if os.name == "nt":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)
    os.makedirs(WORK, exist_ok=True)
    pipe = Flux2KleinPipeline.from_pretrained("black-forest-labs/FLUX.2-klein-4B", torch_dtype=torch.bfloat16).to("cuda")
    for film, shots in SHOTS.items():
        for n, (look, _) in enumerate(shots):
            for t in range(2):
                path = os.path.join(WORK, "%s_%d_%d.png" % (film, n, t))
                if os.path.exists(path):
                    continue
                g = torch.Generator("cuda").manual_seed(9100 + 31 * n + 7 * t + len(film))
                img = pipe(prompt=look + ", " + STYLE, width=W, height=H, num_inference_steps=4, guidance_scale=1.0,
                           generator=g).images[0]
                img.save(path)
                print("frame", film, n, t, flush=True)


def wsl(path):
    p = os.path.abspath(path).replace("\\", "/")
    return "/mnt/%s%s" % (p[0].lower(), p[2:])


def tasks():
    pick_path = os.path.join(ROOT, "tools", "films_pick.json")
    pick = json.load(open(pick_path, encoding="utf-8")) if os.path.exists(pick_path) else {}
    nf = int(SECS * FPS) + 1
    silent = os.path.join(WORK, "silence.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "%.2f" % (SECS + 0.5),
                    silent], check=True)
    out = []
    for film, shots in SHOTS.items():
        for n, (look, motion) in enumerate(shots):
            key = "%s_%d" % (film, n)
            kf = os.path.join(WORK, "%s_%d.png" % (key, int(pick.get(key, 0))))
            out.append({"prompt": "%s, %s. %s" % (look, motion, STYLE), "negative_prompt": "low quality, worst quality, deformed, "
                        "distorted, watermark, text, subtitles, people, faces", "audio_path": wsl(silent), "image_path": wsl(kf),
                        "conditionings": [[wsl(kf), 0, 1.0]], "output_path": wsl(os.path.join(WORK, key + ".mp4")),
                        "width": W, "height": H, "num_frames": nf, "frame_rate": FPS, "num_inference_steps": 30,
                        "video_cfg_guidance_scale": 3.0, "video_stg_guidance_scale": 1.0, "video_rescale_scale": 0.7,
                        "a2v_guidance_scale": 1.0, "seed": 4200 + n + (100 if film == "ending" else 0), "is_singer": False})
    json.dump(out, open(os.path.join(WORK, "ltx_tasks.json"), "w", encoding="utf-8"), indent=1)
    print(len(out), "tasks ->", os.path.join(WORK, "ltx_tasks.json"))


def cut():
    os.makedirs(OUT, exist_ok=True)
    font = os.path.join(ROOT, "assets", "fonts", "Barlow-Regular.ttf").replace("\\", "/").replace(":", "\\:")
    for film, shots in SHOTS.items():
        clips = [os.path.join(WORK, "%s_%d.mp4" % (film, n)) for n in range(len(shots))]
        clips = [c for c in clips if os.path.exists(c)]
        if not clips:
            print(film, ": no clips")
            continue
        # The shots one after another with half-second fades (xfade), silent.
        fade, dur = 0.5, SECS
        inputs, flt, last, t = [], [], "[0:v]", dur
        for c in clips:
            inputs += ["-i", c]
        for i in range(1, len(clips)):
            flt.append("%s[%d:v]xfade=transition=fade:duration=%.2f:offset=%.2f[v%d]" % (last, i, fade, t - fade, i))
            last = "[v%d]" % i
            t += dur - fade
        total = t
        tail = "fade=t=in:st=0:d=0.8,fade=t=out:st=%.2f:d=1.0" % (total - 1.0)
        if TITLE[film]:
            tail += (",drawtext=fontfile='%s':text='%s':fontcolor=white:fontsize=96:x=(w-text_w)/2:y=(h-text_h)/2-40:"
                     "alpha='if(lt(t,%.2f),0,min(1,(t-%.2f)/1.0))'" % (font, TITLE[film], total - 4.0, total - 4.0))
            tail += (",drawtext=fontfile='%s':text='%s':fontcolor=0xff7a4a:fontsize=58:x=(w-text_w)/2:y=(h/2)+40:"
                     "alpha='if(lt(t,%.2f),0,min(1,(t-%.2f)/1.0))'" % (font, SUBTITLE[film], total - 3.4, total - 3.4))
        flt.append("%s%s,format=yuv420p[out]" % (last if len(clips) > 1 else "[0:v]", "," + tail))
        joined = os.path.join(WORK, film + "_joined.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(flt), "-map", "[out]", "-r", str(FPS),
                        "-c:v", "libx264", "-crf", "16", joined], check=True)
        # AV1 (SVT-AV1) in IVF for the game: 1216 x 704, 25 fps.
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", joined, "-c:v", "libsvtav1", "-preset", "6", "-crf", "34",
                        "-g", "50", "-pix_fmt", "yuv420p", "-f", "ivf", os.path.join(OUT, film + ".ivf")], check=True)
        # The sound: the film's piece of music, faded in and out, as long as the picture.
        music = os.path.join(ROOT, "assets", "music", MUSIC[film] + ".ogg")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", music, "-t", "%.2f" % total, "-af",
                        "afade=t=in:st=0:d=1.5,afade=t=out:st=%.2f:d=2.0" % (total - 2.0), "-c:a", "libvorbis", "-q:a", "4",
                        os.path.join(OUT, film + ".ogg")], check=True)
        # A preview with sound (for looking, not shipped).
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", joined, "-i", os.path.join(OUT, film + ".ogg"), "-c:v", "copy",
                        "-c:a", "aac", "-shortest", os.path.join(WORK, film + "_preview.mp4")], check=True)
        print(film, "%.1f s" % total, os.path.getsize(os.path.join(OUT, film + ".ivf")) // 1024, "KB")


if __name__ == "__main__":
    {"frames": frames, "tasks": tasks, "cut": cut}[sys.argv[1]]()

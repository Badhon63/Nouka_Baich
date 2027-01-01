"""Browser (pygbag) build-er jonno ekta chhoto 'web_build/' folder banay.

  python build_web.py        (ba: python tools/build_web.py, jodi tools/ folder-e thake)

- main.py copy kore
- shudhu game-e je image gulo lage segulo niye, adha size-e chhoto kore
- sound (mp3) gulo ogg-te convert kore (browser-e mp3 chole na). ffmpeg lagbe ba `pip install imageio-ffmpeg`.
"""
import os
import shutil
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
# build_web.py nouka/ folder-e (main.py-er pashe) thakle ba tools/ folder-e thakle, duto-tei kaj kore
ROOT = HERE if os.path.exists(os.path.join(HERE, "main.py")) else os.path.dirname(HERE)
OUT = os.path.join(ROOT, "web_build")
SCALE = 0.5

USED = [
    "bank_road.png", "river_water.png", "clouds.png", "hyacinth.png",
    "wave.png", "small_boat.png",
    "boat_frame1.png", "boat_frame2.png",
    "lal_tara1.png", "lal_tara2.png", "nil_bijoy1.png", "nil_bijoy2.png",
    "sobuj_panshi1.png", "sobuj_panshi2.png",
    "starting_point.png", "ending_point.png",
    "village_compound.png", "village_house.png", "primary_school.png", "tree.png",
]

# game-e je naame sound khoje -> source file-er shombhabbo naam (staring_crowd = apnar file-er naam)
SOUNDS = {
    "bg_song1": ["bg_song1"], "bg_song2": ["bg_song2"], "bg_song3": ["bg_song3"],
    "wave_sound": ["wave_sound"],
    "starting_crowd": ["starting_crowd", "staring_crowd"],
    "ending_crowd": ["ending_crowd"],
}
SOUND_DIRS = [os.path.join(ROOT, "assets", d) for d in ("sounds", "New folder")] + [os.path.join(ROOT, "assets")]


def find_sound(names):
    for d in SOUND_DIRS:
        for n in names:
            for ext in (".mp3", ".ogg", ".wav"):
                p = os.path.join(d, n + ext)
                if os.path.exists(p):
                    return p
    return None


def get_ffmpeg():
    """system-e ffmpeg thakle sheta, na thakle `pip install imageio-ffmpeg`-er bhitorer ffmpeg."""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def to_ogg(ffmpeg, src, dst):
    base = [ffmpeg, "-y", "-loglevel", "error", "-i", src, "-vn", "-ac", "2", "-ar", "44100"]
    for codec in (["-c:a", "libvorbis", "-q:a", "3"], ["-c:a", "vorbis", "-strict", "-2", "-b:a", "128k"]):
        r = subprocess.run(base + codec + [dst], capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(dst):
            return True
    print("ffmpeg error:", r.stderr.strip()[:300])
    return False


def convert_sounds():
    os.makedirs(os.path.join(OUT, "assets", "sounds"), exist_ok=True)
    ffmpeg = get_ffmpeg()
    if ffmpeg is None:
        print("WARNING: ffmpeg paoa jay ni - sound web build-e jabe na.")
        print("         Solution: pip install imageio-ffmpeg   (tarpor abar ei script chalan)")
        return
    total = 0
    for out_name, names in SOUNDS.items():
        src = find_sound(names)
        if not src:
            print("missing sound (skipped):", out_name)
            continue
        dst = os.path.join(OUT, "assets", "sounds", out_name + ".ogg")
        if to_ogg(ffmpeg, src, dst):
            total += os.path.getsize(dst)
    print("sounds ready: %.1f MB" % (total / 1e6))


def copy_main():
    """main.py web_build-e copy kore, kintu Bengali comment/docstring bad diye (shudhu ASCII).
    Karon Windows-e pygbag main.py-ke cp1252 dhore pore ar non-ASCII char-e UnicodeDecodeError dey."""
    with open(os.path.join(ROOT, "main.py"), encoding="utf-8") as f:
        src = f.read()
    ascii_src = src.encode("ascii", "ignore").decode("ascii")
    compile(ascii_src, "main.py", "exec")                  # kete felar por-o code thik ache kina
    with open(os.path.join(OUT, "main.py"), "w", encoding="utf-8", newline="\n") as f:
        f.write(ascii_src)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "assets"))
    copy_main()
    total = 0
    for name in USED:
        src = os.path.join(ROOT, "assets", name)
        if not os.path.exists(src):
            print("missing (skipped):", name)
            continue
        im = Image.open(src).convert("RGBA")
        im = im.resize((max(1, round(im.width * SCALE)), max(1, round(im.height * SCALE))), Image.LANCZOS)
        dst = os.path.join(OUT, "assets", name)
        im.save(dst, optimize=True)
        total += os.path.getsize(dst)
    print("images ready: %.1f MB" % (total / 1e6))
    convert_sounds()


if __name__ == "__main__":
    sys.exit(main())
"""Check brightness and the menu transition in actual back buffers (issue #1).

  python tools/lab/check_widescreen.py [3840x2160]
"""
import os
import sys

import lab


def check(width, height):
    # At brightness 192 the game blends white with alpha 64 over the finished picture.
    # Even the darkest channel must reach 64, including pixels outside the 4:3 layout.
    frames = {1120: "main menu", 1219: "fade to black", 2350: "training intro", 2510: "fight"}
    copy = lab.ensure_copy(os.path.join(lab.REPO, "build", "lab-wide"))
    ini = f"""[video]
mode = borderless
resolution = {width}x{height}
aspect = wide
menus = wide
antialiasing = 0
[net]
transport = enet
""" + lab.GUARD + """fast = 1
autoquit_frame = 2550
script = lab-script.txt
shots = """ + ",".join(map(str, frames)) + "\n"
    lab.install(copy, ini, [f"{n} enter" for n in range(200, 2201, 200)])
    game = lab.Game(copy, "-nosound -nomusic -noinitfile -brightness 192")
    result = game.wait(180)
    if game.exit_code() != 0:
        raise RuntimeError(result)
    for frame, scene in frames.items():
        path = os.path.join(copy, "screenshots", f"meleenet_f{frame:06d}.bmp")
        w, h, rows = lab.read_bmp(path)
        if (w, h) != (width, height):
            raise RuntimeError(f"{scene}: unexpected frame size {w}x{h}")
        lo, hi = min(map(min, rows)), max(map(max, rows))
        print(f"{w}x{h} {scene}: RGB range {lo}..{hi}")
        # A fully faded frame has just the brightness layer. Allow one unit of rounding.
        if lo < 63 or lo > 65 or (hi <= 65) != (frame == 1219):
            raise RuntimeError(f"{scene}: check brightness and fade coverage in {path}")


if __name__ == "__main__":
    for size in sys.argv[1:] or ["1280x720", "1680x720"]:
        check(*map(int, size.split("x")))

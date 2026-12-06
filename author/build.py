"""Assemble film.json from the unit authoring modules. Run: python3 build.py"""
import json, sys
from common import TILE
from u1 import u1
units = [u1()]
try:
    from u2 import u2; units += u2()
    from u3 import u3; units.append(u3())
    from u4 import u4; units.append(u4())
except ImportError as e:
    print('partial film:', e)
film = {
    "title": "3.2 Quadrillion", "width": 1920, "height": 1080, "fps": 30, "duration": 154.42, "msaa": 4, "assets": "assets/",
    "audio": {"preview": "assets/audio/film-mix.m4a"},
    "fonts": {"Inter Display": "fonts/InterDisplay-SemiBold.otf", "Inter": "fonts/Inter-Medium.otf", "Crimson": "fonts/CrimsonText-Regular.ttf", "CrimsonB": "fonts/CrimsonText-Bold.ttf", "Mono": "fonts/AnonymousPro-Regular.ttf"},
    "fonts3d": {"display": "fonts/InterDisplay-Bold.otf"},
    "tileStyle": TILE,
    "textures": {
        "floorTiles": {"gen": "cells", "w": 512, "h": 512, "grid": [8, 8], "bg": "#5e6670", "colors": [[1.0, "#8a939e"]], "margin": [0.025, 0.025], "repeat": [18, 18], "alphaJitter": 0.25, "seed": 4},
        "rackFace": {"gen": "cells", "w": 256, "h": 1024, "grid": [2, 22], "bg": "#2b3038", "colors": [[0.85, "#3a414b"], [0.15, "#1a1e24"]], "margin": [0.08, 0.18], "seed": 8},
        "rackLeds": {"gen": "cells", "w": 256, "h": 1024, "grid": [6, 44], "bg": "#000000", "colors": [[0.045, "#39ff8a"], [0.03, "#4fb4ff"], [0.01, "#ffb02e"], [0.004, "#ff4a3a"]], "margin": [0.5, 0.55], "seed": 9},
        "nightSky": {"gen": "linear", "w": 4, "h": 512, "stops": [[0, "#02040b"], [0.42, "#0a1430"], [0.5, "#1c2a4a"], [0.53, "#2a2230"], [1, "#05060a"]]},
        "streets": {"gen": "cells", "w": 1024, "h": 1024, "grid": [4, 4], "bg": "#ff9a42", "colors": [[1.0, "#000000"]], "margin": [0.2, 0.2], "repeat": [5.5, 5.5]},
        "streetsFar": {"gen": "cells", "w": 1024, "h": 1024, "grid": [32, 32], "bg": "#000000", "colors": [[0.5, "#ff9a42"], [0.5, "#000000"]], "margin": [0.85, 0.85], "repeat": [6, 6], "seed": 21},
        "facade": {"gen": "cells", "w": 256, "h": 1024, "grid": [12, 60], "bg": "#9aa3ad", "colors": [[1.0, "#3a4350"]], "margin": [0.18, 0.3]},
        "windows": {"gen": "cells", "w": 256, "h": 1024, "grid": [12, 60], "bg": "#000000", "colors": [[0.28, "#ffd08a"], [0.12, "#ffe7c2"], [0.08, "#9fd0ff"]], "margin": [0.18, 0.3], "alphaJitter": 0.6, "seed": 33},
        "earthDay": {"file": "tex/earth_atmos_2048.jpg"},
        "earthNight": {"file": "tex/earth_lights_2048.png"},
        "floorWood": {"gen": "noise", "w": 512, "h": 512, "scale": [3, 40], "palette": ["#3a2618", "#5a3a22", "#4a2f1c", "#6a4528"], "octaves": 5, "repeat": [4, 4], "seed": 11},
        "wood": {"gen": "noise", "w": 1024, "h": 512, "scale": [2, 26], "palette": ["#5c3a22", "#7a4e2c", "#6a4226", "#8a5a34"], "octaves": 5, "rings": 3.0, "seed": 12},
        "glow": {"gen": "radial", "size": 256, "stops": [[0, "rgba(255,220,160,1)"], [0.4, "rgba(255,180,90,0.35)"], [1, "rgba(255,160,60,0)"]]},
        "cityNight": {"gen": "canvas", "w": 768, "h": 960, "ops": [
            {"op": "grad", "stops": [[0, "#03050d"], [0.6, "#0c1630"], [1, "#1a2440"]]},
            {"op": "circle", "x": 600, "y": 140, "r": 26, "fill": "#e8ecf5"},
            {"op": "skyline", "base": 760, "minW": 28, "maxW": 70, "minH": 110, "maxH": 360, "fill": "#0e1320", "lit": "#ffcf80", "litP": 0.35, "seed": 4, "gap": 2},
            {"op": "skyline", "base": 960, "minW": 40, "maxW": 110, "minH": 160, "maxH": 420, "fill": "#080b12", "lit": "#ffd28a", "litP": 0.45, "seed": 9, "gap": 3}]},
        "cityDawn": {"gen": "canvas", "w": 768, "h": 960, "ops": [
            {"op": "grad", "stops": [[0, "#6f9fd6"], [0.35, "#b9c9de"], [0.55, "#f6cf9c"], [0.68, "#ffb06a"], [1, "#e88a50"]]},
            {"op": "circle", "x": 520, "y": 560, "r": 62, "fill": "#fff3d6"}, {"op": "circle", "x": 520, "y": 560, "r": 120, "fill": "#ffe3b0", "alpha": 0.35},
            {"op": "skyline", "base": 760, "minW": 28, "maxW": 70, "minH": 110, "maxH": 360, "fill": "#6a5560", "lit": "#ffd89a", "litP": 0.12, "seed": 4, "gap": 2},
            {"op": "skyline", "base": 960, "minW": 40, "maxW": 110, "minH": 160, "maxH": 420, "fill": "#3e3038", "lit": "#ffcf88", "litP": 0.2, "seed": 9, "gap": 3}]},
        "paper2017": {"gen": "canvas", "w": 1240, "h": 1754, "bg": "#f6f1e6", "ops": [
            {"op": "text", "text": "Attention Is All You Need", "x": 620, "y": 250, "align": "center", "font": "700 84px Crimson", "fill": "#16120e"},
            {"op": "para", "text": "Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Łukasz Kaiser, Illia Polosukhin", "x": 160, "y": 350, "w": 930, "lh": 44, "font": "400 34px Crimson", "fill": "#3a332b"},
            {"op": "text", "text": "Google Brain · Google Research · University of Toronto", "x": 620, "y": 470, "align": "center", "font": "italic 400 32px Crimson", "fill": "#4a4238"},
            {"op": "text", "text": "Abstract", "x": 620, "y": 590, "align": "center", "font": "700 44px Crimson", "fill": "#16120e"},
            {"op": "bars", "x": 190, "y": 700, "n": 1, "step": 0, "bw": 860, "min": 8, "max": 8, "fill": "#9b948a"},
            {"op": "rect", "x": 190, "y": 640, "w": 860, "h": 9, "fill": "#a9a297"}, {"op": "rect", "x": 190, "y": 680, "w": 860, "h": 9, "fill": "#a9a297"}, {"op": "rect", "x": 190, "y": 720, "w": 860, "h": 9, "fill": "#a9a297"},
            {"op": "rect", "x": 190, "y": 760, "w": 860, "h": 9, "fill": "#a9a297"}, {"op": "rect", "x": 190, "y": 800, "w": 860, "h": 9, "fill": "#a9a297"}, {"op": "rect", "x": 190, "y": 840, "w": 620, "h": 9, "fill": "#a9a297"},
            {"op": "text", "text": "1  Introduction", "x": 120, "y": 980, "font": "700 40px Crimson", "fill": "#16120e"},
            {"op": "rect", "x": 120, "y": 1020, "w": 1000, "h": 9, "fill": "#b4ad a2".replace(" ", "")}, {"op": "rect", "x": 120, "y": 1060, "w": 1000, "h": 9, "fill": "#b4ada2"}, {"op": "rect", "x": 120, "y": 1100, "w": 1000, "h": 9, "fill": "#b4ada2"},
            {"op": "rect", "x": 120, "y": 1140, "w": 1000, "h": 9, "fill": "#b4ada2"}, {"op": "rect", "x": 120, "y": 1180, "w": 1000, "h": 9, "fill": "#b4ada2"}, {"op": "rect", "x": 120, "y": 1220, "w": 760, "h": 9, "fill": "#b4ada2"},
            {"op": "rect", "x": 120, "y": 1300, "w": 1000, "h": 9, "fill": "#b4ada2"}, {"op": "rect", "x": 120, "y": 1340, "w": 1000, "h": 9, "fill": "#b4ada2"}, {"op": "rect", "x": 120, "y": 1380, "w": 1000, "h": 9, "fill": "#b4ada2"},
            {"op": "rect", "x": 120, "y": 1420, "w": 1000, "h": 9, "fill": "#b4ada2"}, {"op": "rect", "x": 120, "y": 1460, "w": 880, "h": 9, "fill": "#b4ada2"},
            {"op": "text", "text": "31st Conference on Neural Information Processing Systems (NIPS 2017), Long Beach, CA, USA.", "x": 120, "y": 1640, "font": "400 26px Crimson", "fill": "#5a5248"}]},
        "paperPage": {"gen": "canvas", "w": 620, "h": 877, "bg": "#efe9dc", "ops": [
            {"op": "rect", "x": 60, "y": 80, "w": 500, "h": 5, "fill": "#b4ada2"}, {"op": "rect", "x": 60, "y": 100, "w": 500, "h": 5, "fill": "#b4ada2"}, {"op": "rect", "x": 60, "y": 120, "w": 500, "h": 5, "fill": "#b4ada2"},
            {"op": "rect", "x": 150, "y": 180, "w": 320, "h": 380, "fill": "#e2dccf", "stroke": "#8f877b", "lw": 3},
            {"op": "rect", "x": 60, "y": 620, "w": 500, "h": 5, "fill": "#b4ada2"}, {"op": "rect", "x": 60, "y": 640, "w": 500, "h": 5, "fill": "#b4ada2"}, {"op": "rect", "x": 60, "y": 660, "w": 420, "h": 5, "fill": "#b4ada2"}]},
        "bookSpine": {"gen": "canvas", "w": 64, "h": 256, "bg": "#d8d0c0", "ops": [{"op": "rect", "x": 0, "y": 26, "w": 64, "h": 6, "fill": "#b89a50"}, {"op": "rect", "x": 0, "y": 222, "w": 64, "h": 6, "fill": "#b89a50"}, {"op": "rect", "x": 14, "y": 70, "w": 36, "h": 90, "fill": "#e8dcc0", "alpha": 0.35}]},
    },
    "units": units,
}
json.dump(film, open('/home/claude/q3d/film.json', 'w'), indent=1)
print('units', [u['id'] for u in units], 'objects', sum(len(u['objects']) for u in units))

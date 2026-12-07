"""The place that holds the whole film: a model-maker's workbench by a window, late afternoon.
Bench top at y = 0, running along x from -2.6 to 4.2 m; the camera looks at it from the front (+z)."""
from common import k

def bench_objects():
    o = []
    o.append({"id": "benchTop", "type": "mesh", "geo": {"type": "box", "args": [6.8, 0.06, 0.95]}, "p": [0.8, -0.03, 0.0], "receiveShadow": True, "castShadow": True,
              "mat": {"map": "beech", "roughness": 0.55, "color": "#ffffff"}})
    o.append({"id": "benchFront", "type": "mesh", "geo": {"type": "box", "args": [6.8, 0.12, 0.05]}, "p": [0.8, -0.09, 0.47], "mat": {"map": "beech", "roughness": 0.6, "color": "#d9c8ad"}})
    o.append({"id": "floor", "type": "mesh", "geo": {"type": "plane", "args": [20, 20]}, "r": [-90, 0, 0], "p": [0.8, -0.9, 2], "mat": {"color": "#3b332c", "roughness": 0.9}})
    # back wall (plaster), window with sky, pegboard and a shelf
    o.append({"id": "wall", "type": "mesh", "geo": {"type": "plane", "args": [12, 4]}, "p": [0.8, 1.2, -0.62], "receiveShadow": True, "mat": {"map": "plaster", "roughness": 0.95}})
    o.append({"id": "window", "type": "mesh", "geo": {"type": "plane", "args": [1.5, 0.95]}, "p": [0.95, 0.88, -0.615], "mat": {"type": "basic", "map": "windowSky", "toneMapped": True}})
    for (x, y, w, h) in [(0.95, 1.37, 1.58, 0.05), (0.95, 0.39, 1.58, 0.05), (0.18, 0.88, 0.05, 1.03), (1.72, 0.88, 0.05, 1.03), (0.95, 0.88, 0.03, 0.95), (0.95, 0.88, 1.5, 0.03)]:
        o.append({"type": "mesh", "geo": {"type": "box", "args": [w, h, 0.05]}, "p": [x, y, -0.6], "castShadow": True, "mat": {"color": "#efe7da", "roughness": 0.6}})
    o.append({"id": "pegboard", "type": "mesh", "geo": {"type": "box", "args": [1.9, 0.75, 0.012]}, "p": [-1.45, 0.72, -0.6], "receiveShadow": True, "mat": {"map": "pegboard", "roughness": 0.8}})
    for i, (x, h, c) in enumerate([(-2.2, 0.32, "#8e9aa3"), (-2.05, 0.42, "#c94f2c"), (-1.85, 0.26, "#e2b23a"), (-0.9, 0.36, "#8e9aa3"), (-0.75, 0.22, "#2f5d7c")]):
        o.append({"type": "mesh", "geo": {"type": "box", "args": [0.03, h, 0.012]}, "p": [x, 0.95 - h / 2, -0.585], "castShadow": True, "mat": {"color": c, "roughness": 0.5, "metalness": 0.3}})
    o.append({"id": "shelf", "type": "mesh", "geo": {"type": "box", "args": [1.7, 0.03, 0.22]}, "p": [2.75, 0.72, -0.5], "castShadow": True, "receiveShadow": True, "mat": {"map": "beech", "roughness": 0.55}})
    o.append({"id": "shelfBooks", "type": "inst", "p": [2.75, 0.735, -0.5], "seed": 71, "castShadow": True, "receiveShadow": True,
              "layout": {"grid": [48, 1, 1], "spacing": [0.033, 1, 1], "jitter": [0.004, 0, 0.02]}, "size": [0.029, 0.25, 0.17], "sizeJitter": [0.25, 0.15, 0.08],
              "palette": ["#7c3324", "#2e4c6c", "#3d5b40", "#8a6a2c", "#5b304c", "#c7b897", "#21385a", "#6b3d20", "#a23d2c", "#33302c"],
              "geo": {"type": "box", "args": [1, 1, 1]}, "mat": {"color": "#ffffff", "map": "bookSpine", "roughness": 0.75}})
    # props that say "model-maker": cutting mats, paint pots, a brush jar, a steel rule
    for (x, z, w, d) in [(-1.4, -0.05, 1.35, 0.78), (0.45, -0.05, 1.25, 0.78)]:
        o.append({"type": "mesh", "geo": {"type": "box", "args": [w, 0.003, d]}, "p": [x, 0.0015, z], "receiveShadow": True, "mat": {"map": "cuttingMat", "roughness": 0.85}})
    for i, (x, z, c) in enumerate([(-2.35, 0.3, "#d94a2b"), (-2.27, 0.36, "#2d6a8f"), (-2.2, 0.29, "#e8b53a"), (-2.31, 0.22, "#3f7d4e")]):
        o.append({"type": "mesh", "geo": {"type": "cyl", "args": [0.022, 0.022, 0.035, 32]}, "p": [x, 0.0175, z], "castShadow": True, "receiveShadow": True, "mat": {"color": "#f2efe8", "roughness": 0.4}})
        o.append({"type": "mesh", "geo": {"type": "cyl", "args": [0.023, 0.023, 0.008, 32]}, "p": [x, 0.039, z], "castShadow": True, "mat": {"color": c, "roughness": 0.35}})
    o.append({"type": "mesh", "geo": {"type": "cyl", "args": [0.035, 0.03, 0.1, 32, 1, True]}, "p": [-2.4, 0.05, 0.05], "castShadow": True, "mat": {"color": "#9fb6c3", "roughness": 0.1, "metalness": 0.0, "transparent": True, "opacity": 0.55, "side": "double"}})
    for j in range(5):
        o.append({"type": "mesh", "geo": {"type": "cyl", "args": [0.004, 0.003, 0.2, 10]}, "p": [-2.4 + (j - 2) * 0.008, 0.11, 0.05 + (j % 2) * 0.008], "r": [(j - 2) * 6, 0, (j - 2) * 5], "castShadow": True, "mat": {"color": ["#b5452c", "#2f2f2f", "#c9a24a", "#3c6f8a", "#7a4a2a"][j], "roughness": 0.4}})
    return o

def bench_lights():
    return [{"type": "hemi", "color": "#fff1dc", "ground": "#8c7660", "intensity": 0.9},
            {"id": "sun", "type": "dir", "color": "#ffd9ab", "intensity": 2.6, "p": [1.6, 2.2, -2.6], "target": [0, 0, 0], "castShadow": True, "follow": [0.9, 1.5, -1.6],
             "shadow": {"area": 0.6, "size": 2048, "far": 8, "bias": -0.0003, "normalBias": 0.004, "radius": 5}},
            {"type": "point", "color": "#cfdcff", "intensity": 0.6, "distance": 6, "decay": 2, "p": [0.8, 1.4, 2.2]}]

TEXTURES = {
    "beech": {"gen": "noise", "w": 1024, "h": 512, "scale": [2, 34], "palette": ["#c9a77d", "#d9b88c", "#c49f72", "#dcbf96"], "octaves": 5, "rings": 2.0, "repeat": [3, 1], "seed": 31},
    "plaster": {"gen": "noise", "w": 512, "h": 512, "scale": [24, 24], "palette": ["#d9ccb6", "#e2d6c1", "#d2c4ad"], "octaves": 4, "repeat": [4, 2], "seed": 32},
    "pegboard": {"gen": "cells", "w": 512, "h": 256, "grid": [40, 16], "bg": "#b9946a", "colors": [[1.0, "#4a3a2a"]], "margin": [0.8, 0.8], "repeat": [2, 2]},
    "cuttingMat": {"gen": "cells", "w": 1024, "h": 1024, "grid": [32, 32], "bg": "#8fc0a0", "colors": [[1.0, "#2f6b4f"]], "margin": [0.04, 0.04], "repeat": [1, 1]},
    "facade2": {"gen": "cells", "w": 256, "h": 1024, "grid": [6, 24], "bg": "#ffffff", "colors": [[1.0, "#55626e"]], "margin": [0.34, 0.45]},
    "windows2": {"gen": "cells", "w": 256, "h": 1024, "grid": [6, 24], "bg": "#000000", "colors": [[0.12, "#ffcf86"], [0.05, "#fff0d0"]], "margin": [0.34, 0.45], "seed": 41},
    "rule": {"gen": "canvas", "w": 2048, "h": 72, "bg": "#c9ced3", "ops": [{"op": "bars", "x": 6, "y": 18, "n": 200, "step": 10.2, "bw": 2, "min": 14, "max": 30, "fill": "#2a2c30", "seed": 2}]},
    "windowSky": {"gen": "canvas", "w": 768, "h": 480, "ops": [
        {"op": "grad", "stops": [[0, "#9ec3e6"], [0.55, "#f7dcb3"], [1, "#f3b878"]]},
        {"op": "skyline", "base": 480, "minW": 30, "maxW": 80, "minH": 60, "maxH": 190, "fill": "#a88d86", "seed": 6, "gap": 3},
        {"op": "circle", "x": 600, "y": 300, "r": 40, "fill": "#fff3da"}]},
}

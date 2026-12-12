"""Frame moldings for billboard and LED screen blocks, MiniaTuria style (32 px per block).
Writes textures (frame_h / frame_v / edge / side) and the frame strip models. Run from the repo root."""
import json, os
import numpy as np
from PIL import Image

M = 'cozybillboards'
A = f'src/main/resources/assets/{M}'
T = 32
rng = np.random.default_rng(11)

def c(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)

# profile from the board's outer edge inwards, 4 px (= 2 model units), per side
STYLES = {
    # painted cream molding with a gold lip, like MiniaTuria's white facade signs
    'led_screen': dict(
        dark=c('6f5f52'), light=c('fffaf0'), mid=c('efe3cf'), shade=c('d6c4a8'),
        gold=c('d9b45e'), gold_dark=c('a7843c'), side=c('eee2cd'), side_line=c('d2c1a5')),
    # dark wood molding with a gold lip
    'billboard': dict(
        dark=c('2e1a10'), light=c('9a6a45'), mid=c('70472b'), shade=c('553420'),
        gold=c('e0bd6a'), gold_dark=c('a8843e'), side=None, side_line=None),
}

def profile(st, side):
    lit = side in ('up', 'left')
    return [st['dark'], st['light'] if lit else st['shade'], st['mid'], st['gold'] if lit else st['gold_dark']]

def noise(a, amt=3.0):
    return a + rng.normal(0, amt, a.shape[:2])[..., None]

def save(a, path):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path)

def textures(name, st):
    h = np.zeros((T, T, 3), np.float32) + st['mid']
    v = np.zeros((T, T, 3), np.float32) + st['mid']
    for i, col in enumerate(profile(st, 'up')): h[i, :] = col
    for i, col in enumerate(profile(st, 'down')): h[T - 1 - i, :] = col
    for i, col in enumerate(profile(st, 'left')): v[:, i] = col
    for i, col in enumerate(profile(st, 'right')): v[:, T - 1 - i] = col
    save(noise(h, 2.5), f'{A}/textures/block/{name}_frame_h.png')
    save(noise(v, 2.5), f'{A}/textures/block/{name}_frame_v.png')
    save(noise(np.zeros((T, T, 3), np.float32) + st['shade'], 2.5), f'{A}/textures/block/{name}_frame_edge.png')
    if st['side'] is not None:   # painted block sides with soft panel lines
        s = np.zeros((T, T, 3), np.float32) + st['side']
        y = np.arange(T)[:, None]; x = np.arange(T)[None, :]
        s[(x == 0) | (x == T - 1) | (y == 0) | (y == T - 1)] = st['side_line']
        s[(x % 16 == 15) & (y > 1) & (y < T - 2)] = (st['side'] + st['side_line']) / 2
        save(noise(s, 2.0), f'{A}/textures/block/{name}_side.png')

def box(fr, to, face, edge):
    x0, y0, z0 = fr; x1, y1, z1 = to
    f = {"north": {"uv": [16 - x1, 16 - y1, 16 - x0, 16 - y0], "texture": face},
         "south": {"uv": [x0, 16 - y1, x1, 16 - y0], "texture": edge},
         "east": {"uv": [16 - z1, 16 - y1, 16 - z0, 16 - y0], "texture": edge},
         "west": {"uv": [z0, 16 - y1, z1, 16 - y0], "texture": edge},
         "up": {"uv": [x0, z0, x1, z1], "texture": edge},
         "down": {"uv": [x0, 16 - z1, x1, 16 - z0], "texture": edge}}
    return {"from": fr, "to": to, "faces": f}

def models(name, width=2.0, proud=1.0):
    # model space for facing north: the block's front is z = 0, the viewer's LEFT is +x
    w = width
    # vertical strips sit a hair lower than horizontal ones so the corners never z-fight
    sides = {"up": ([0, 16 - w, -proud], [16, 16, 0], 'h'),
             "down": ([0, 0, -proud], [16, w, 0], 'h'),
             "left": ([16 - w, 0, -proud * 0.98], [16, 16, 0], 'v'),
             "right": ([0, 0, -proud * 0.98], [w, 16, 0], 'v')}
    for s, (fr, to, hv) in sides.items():
        tex = f"{M}:block/{name}_frame_{hv}"
        m = {"parent": "block/block",
             "textures": {"face": tex, "edge": f"{M}:block/{name}_frame_edge", "particle": tex},
             "elements": [box(fr, to, "#face", "#edge")]}
        with open(f'{A}/models/block/{name}_frame_{s}.json', 'w') as fh:
            fh.write(json.dumps(m, indent=1) + '\n')

if __name__ == '__main__':
    for name, st in STYLES.items():
        textures(name, st)
        models(name)

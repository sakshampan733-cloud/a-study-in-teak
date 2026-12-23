# The film from the refined suite:  Blender -b build/hyper/suite.blend --python tools/walk/hyper/film.py -- <out dir> <samples> <w>x<h> [shot,shot]
# Frames already on disk are skipped, so a stopped render carries on. FRAMES=first,mid,last or a step (every nth) for tests; DEV=CPU|GPU.
import bpy, sys, math, time, os
from mathutils import Vector, noise
a = sys.argv[sys.argv.index("--") + 1:]; s = bpy.context.scene; c = s.cycles
exec(open("tools/walk/hyper/refine.py").read())
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices(); [setattr(d, "use", d.type == "METAL") for d in p.devices]
c.device = os.environ.get("DEV", "GPU"); c.samples = int(a[1]); s.render.resolution_x, s.render.resolution_y = map(int, a[2].split("x")); s.render.resolution_percentage = 100
c.use_auto_tile = True; c.tile_size = 1024; s.render.use_persistent_data = True; s.render.image_settings.file_format = "PNG"; s.render.fps = 24
s.render.use_motion_blur = True; s.render.motion_blur_shutter = .5; c.use_animated_seed = False
L = 4350                                                                 # rooms with no daylight: the camera is balanced for the lamps
#   name, frames, (from, at), (from, at), lens, f, {ev, wb}
SHOTS = [
 ("01_study", 168, ((3.70, -2.30, 1.40), (1.75, -.30, 1.24)), ((3.35, -1.95, 1.38), (1.55, -.30, 1.22)), 24, 5.6, {}),
 ("02_window", 144, ((2.55, -2.05, 1.42), (3.75, -.20, 1.36)), ((3.05, -1.95, 1.42), (3.85, -.20, 1.36)), 24, 5.6, {}),
 ("03_books", 132, ((1.75, -1.55, 1.46), (.85, -.20, 1.38)), ((1.35, -1.50, 1.50), (.75, -.20, 1.40)), 40, 2.8, {}),
 ("04_desk", 144, ((3.55, -.85, 1.34), (2.35, -1.85, .72)), ((3.15, -.75, 1.26), (2.05, -1.90, .74)), 28, 5.6, {}),
 ("05_chair", 132, ((3.50, -2.20, 1.34), (2.36, -1.05, .76)), ((3.62, -1.75, 1.28), (2.36, -1.05, .78)), 35, 4.0, {}),
 ("06_glass", 156, ((2.45, -4.60, 1.48), (2.80, -2.50, 1.50)), ((3.05, -4.35, 1.48), (3.00, -2.50, 1.50)), 30, 5.6, {}),
 ("07_bed", 156, ((3.95, -3.15, 1.42), (2.25, -5.50, .90)), ((3.40, -2.95, 1.40), (2.30, -5.55, .95)), 24, 5.6, {}),
 ("08_pillows", 132, ((1.55, -3.70, 1.22), (2.45, -5.35, .78)), ((1.90, -3.75, 1.20), (2.50, -5.35, .80)), 42, 4.0, {}),
 ("09_table", 120, ((1.98, -4.50, 1.00), (1.15, -5.58, .45)), ((1.80, -4.35, .94), (1.15, -5.58, .47)), 42, 5.6, {"ev": .9}),
 ("10_dress", 156, ((5.10, -4.356, 1.45), (8.40, -4.356, 1.47)), ((6.05, -4.356, 1.45), (8.40, -4.356, 1.50)), 24, 5.6, {"ev": .5}),
 ("11_basin", 132, None, None, 0, 0, {"ev": 1.0, "wb": L}),
 ("12_last", 192, ((1.05, -2.15, 1.42), (3.10, -.25, 1.32)), ((2.82, -2.25, 1.42), (2.82, 0, 1.40)), 18, 8, {}),
]
import re
src = open("tools/walk/hyper/shot.py").read(); m = re.search(r'"basin": \(\(([^)]*)\), \(([^)]*)\), ([\d.]+), ([\d.]+)\)', src)      # the basin view the owner has seen, with a short slide
bf, bt = [tuple(map(float, m.group(i).split(","))) for i in (1, 2)]; side = (Vector(bt) - Vector(bf)).cross(Vector((0, 0, 1))).normalized() * .10
SHOTS = [(n, f, (tuple(Vector(bf) - side), bt), (tuple(Vector(bf) + side), bt), float(m.group(3)), float(m.group(4)), e) if n == "11_basin" else (n, f, A, B, l, fs, e) for n, f, A, B, l, fs, e in SHOTS]
cam = bpy.data.cameras.new("film"); o = bpy.data.objects.new("film", cam); s.collection.objects.link(o); s.camera = o; cam.clip_start = .02; cam.dof.use_dof = True; cam.dof.aperture_blades = 9
EV, WB = s.view_settings.exposure, s.view_settings.white_balance_temperature; pick = a[3].split(",") if len(a) > 3 else None; F = os.environ.get("FRAMES")
for n, N, A, B, lens, fs, e in SHOTS:
    if pick and not any(n.startswith(q) for q in pick): continue
    o.animation_data_clear(); cam.animation_data_clear(); cam.lens = lens; cam.dof.aperture_fstop = fs; s.view_settings.exposure = EV + e.get("ev", 0); s.view_settings.white_balance_temperature = e.get("wb", WB)
    for f in range(0, N + 2):                                            # already moving at the cut, easing a little to its end; the faint sway of a gimbal
        t = (f - 1) / (N - 1); t = t + .10 * math.sin(math.pi * t) * (1 - t) * 1.0; w = [noise.noise(Vector((f / 60, i * 7.3, SHOTS.index((n, N, A, B, lens, fs, e))))) for i in range(3)]
        q = Vector(A[0]).lerp(Vector(B[0]), t) + Vector((w[0], w[1], w[2])) * .004; g = Vector(A[1]).lerp(Vector(B[1]), t); d = g - q; flat = Vector((d.x, d.y, 0))
        o.location = q; o.rotation_mode = "QUATERNION"; r = flat.to_track_quat("-Z", "Y")
        if f and r.dot(last) < 0: r.negate()
        last = r.copy(); o.rotation_quaternion = r; cam.shift_y = lens * d.z / flat.length / cam.sensor_width; cam.dof.focus_distance = d.length
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f); cam.keyframe_insert("shift_y", frame=f); cam.dof.keyframe_insert("focus_distance", frame=f)
    todo = [1, N // 2, N] if F == "ends" else range(1, N + 1, int(F)) if F else range(1, N + 1); os.makedirs(f"{a[0]}/{n}", exist_ok=True)
    for f in todo:
        out = os.path.abspath(f"{a[0]}/{n}/f{f:04d}.png")
        if os.path.exists(out) and os.path.getsize(out) > 1000: continue
        s.frame_set(f); s.render.filepath = out; t0 = time.time(); bpy.ops.render.render(write_still=True); print("FRAME", n, f, round(time.time() - t0, 1), flush=True)

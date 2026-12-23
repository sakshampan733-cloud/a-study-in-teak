# How good can it get: the same frames at rising quality, timed.  Blender -b build/hyper/suite.blend --python tools/walk/hyper/quality.py -- <out dir>
# Finished pictures are skipped. The time of each is kept beside it, so the days for the whole film (1764 frames) are measured, not guessed.
import sys, os, time, json
a = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(a[0]); os.makedirs(OUT, exist_ok=True); src = open("tools/walk/hyper/film.py").read()
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT + "/x", "64", "2560x1080", "none"]; exec(compile(src, "film", "exec"))
#        name      width samples  stop when this clean
TIERS = [("q1", 2560, 128, .01), ("q2", 2560, 256, .005), ("q3", 2560, 768, .002), ("qa", 5120, 128, .01), ("qb", 5120, 224, .004), ("q4", 5120, 448, .002), ("q5", 5120, 900, .001), ("q6", 5120, 2000, .0005)]
def place(shot, f):
    n, N, A, B, lens, fs, e = next(q for q in SHOTS if q[0].startswith(shot)); t = f; q = Vector(A[0]).lerp(Vector(B[0]), t); g = Vector(A[1]).lerp(Vector(B[1]), t); d = g - q; flat = Vector((d.x, d.y, 0))
    o.animation_data_clear(); cam.animation_data_clear(); o.rotation_mode = "QUATERNION"; o.location = q; o.rotation_quaternion = flat.to_track_quat("-Z", "Y"); cam.lens = lens; cam.shift_y = lens * d.z / flat.length / cam.sensor_width; cam.dof.aperture_fstop = fs; cam.dof.focus_distance = d.length
    s.view_settings.exposure = EV + e.get("ev", 0); s.view_settings.white_balance_temperature = e.get("wb", WB)
s.render.use_motion_blur = False
c.samples = 16; s.render.resolution_x, s.render.resolution_y = 640, 270; place("04", .15); s.render.filepath = OUT + "/warm.png"; bpy.ops.render.render(write_still=True)      # loading the room is not part of any picture's time
for q, w, n, th in TIERS:
    for shot, at in (("07", .5), ("04", .15)):
        p_ = f"{OUT}/{q}_{shot}.png"
        if os.path.exists(p_ + ".json"): continue
        place(shot, at); s.render.resolution_x, s.render.resolution_y = w, w * 27 // 64; c.samples = n; c.adaptive_threshold = th; s.render.filepath = p_; t0 = time.time(); bpy.ops.render.render(write_still=True); t = time.time() - t0
        json.dump({"seconds": t, "days": t * 1764 / 86400}, open(p_ + ".json", "w")); print("Q", q, shot, round(t), "s", round(t * 1764 / 86400, 2), "days", flush=True)

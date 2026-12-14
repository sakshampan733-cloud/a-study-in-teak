# stills from the built suite:  Blender -b build/hyper/suite.blend --python tools/walk/hyper/shot.py -- <out dir> <samples> <w>x<h> name[,name]
import bpy, sys, math, time, os
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; s = bpy.context.scene; os.makedirs(a[0], exist_ok=True)
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices(); [setattr(d, "use", d.type == "METAL") for d in p.devices]
s.cycles.device = "GPU"; s.cycles.samples = int(a[1]); s.render.resolution_x, s.render.resolution_y = map(int, a[2].split("x")); s.render.resolution_percentage = 100; s.render.use_persistent_data = True; s.render.image_settings.file_format = "PNG"
#        from                to                  lens f     focus distance (None = the target)
V = {"study": ((3.30, -2.02, 1.42), (1.30, -.20, 1.28), 26, 4.0), "shelves": ((1.45, -1.55, 1.50), (.80, -.2, 1.38), 40, 2.8), "wall": ((2.30, -2.15, 1.45), (2.30, 0, 1.40), 17, 8), "middle": ((2.37, -1.9, 1.45), (2.37, 0, 1.45), 35, 5.6),
     "part": ((3.0, -4.6, 1.45), (2.2, -2.4, 1.35), 28, 5.6), "edge": ((1.95, -1.0, 1.0), (1.45, -.28, .72), 50, 4.0), "chair": ((3.35, -2.5, 1.35), (2.36, -1.05, .72), 35, 4.0), "chairf": ((1.75, -2.35, 1.25), (2.34, -1.1, .75), 38, 4.0), "hero": ((3.62, -2.12, 1.38), (1.62, -.30, 1.22), 24, 5.6), "glass": ((2.72, -4.45, 1.50), (2.95, -2.5, 1.52), 32, 5.6), "pil": ((2.62, -1.22, 1.30), (3.20, -.20, 1.26), 50, 4.0), "door": ((1.30, -1.35, .80), (.80, -.25, .46), 50, 5.6), "grain": ((1.02, -.98, .66), (.86, -.25, .50), 70, 8.0), "bed": ((3.9, -3.2, 1.4), (2.25, -5.5, .82), 24, 4.0)}
c = bpy.data.cameras.new("hy"); o = bpy.data.objects.new("hy", c); s.collection.objects.link(o); s.camera = o; c.clip_start = .02; c.dof.use_dof = True; c.dof.aperture_blades = 9
for n in a[3].split(","):
    f, t, lens, fs = V[n]; o.location = f; d = Vector(t) - Vector(f); flat = Vector((d.x, d.y, 0)); o.rotation_euler = flat.to_track_quat("-Z", "Y").to_euler()      # level camera, verticals stay vertical: the height comes from lens shift, as an architectural photographer does it
    c.lens = lens; c.shift_y = lens * d.z / flat.length / c.sensor_width; c.dof.aperture_fstop = fs; c.dof.focus_distance = d.length; s.render.filepath = os.path.abspath(f"{a[0]}/{n}.png"); t0 = time.time(); bpy.ops.render.render(write_still=True); print("SHOT", n, round(time.time() - t0, 1), flush=True)

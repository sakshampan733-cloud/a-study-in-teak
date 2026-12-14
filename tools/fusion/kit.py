# The kit every Fusion job starts with (see run.py). Solids only, real sizes in mm, named bodies in named components.
# x runs along the wall from its left end, d out from the wall into the room, h up from the floor.
import adsk.core as ac, adsk.fusion as af, math, json, time
app = ac.Application.get(); tb = af.TemporaryBRepManager.get()
T0 = time.time()
ZUP = app.preferences.generalPreferences.defaultModelingOrientation == ac.DefaultModelingOrientations.ZUpModelingOrientation
P3, V3 = ac.Point3D.create, ac.Vector3D.create
def W(x, d, h): return P3(x / 10, -d / 10, h / 10) if ZUP else P3(x / 10, h / 10, d / 10)
def D(x, d, h): return V3(x, -d, h) if ZUP else V3(x, h, d)
NEW = af.FeatureOperations.NewBodyFeatureOperation
U, X_, I_ = af.BooleanTypes.UnionBooleanType, af.BooleanTypes.DifferenceBooleanType, af.BooleanTypes.IntersectionBooleanType

def newdoc():
    doc = app.documents.add(ac.DocumentTypes.FusionDesignDocumentType)
    des = af.Design.cast(app.activeProduct); des.designType = af.DesignTypes.DirectDesignType
    des.fusionUnitsManager.distanceDisplayUnits = af.DistanceUnits.MillimeterDistanceUnits
    return doc, des

def comp(des, name):
    o = des.rootComponent.occurrences.addNewComponent(ac.Matrix3D.create()); o.component.name = name
    return o.component

# ── temporary solids: quick boxes, cylinders, spheres and booleans between them ──
def tbox(x0, d0, h0, x1, d1, h1):
    x0, x1 = sorted((x0, x1)); d0, d1 = sorted((d0, d1)); h0, h1 = sorted((h0, h1))
    return tb.createBox(ac.OrientedBoundingBox3D.create(W((x0 + x1) / 2, (d0 + d1) / 2, (h0 + h1) / 2), D(1, 0, 0), D(0, 1, 0), (x1 - x0) / 10, (d1 - d0) / 10, (h1 - h0) / 10))
def tcyl(a, b, r0, r1=None): return tb.createCylinderOrCone(W(*a), r0 / 10, W(*b), (r0 if r1 is None else r1) / 10)
def tsph(c, r): return tb.createSphere(W(*c), r / 10)
def tmove(b, x, d, h):
    c = tb.copy(b); m = ac.Matrix3D.create(); q = D(x, d, h); q.scaleBy(0.1); m.translation = q; tb.transform(c, m); return c
def union(a, *bs):
    for b in bs: tb.booleanOperation(a, b, U)
    return a
def cut(a, *bs):
    for b in bs: tb.booleanOperation(a, b, X_)
    return a
def put(c, name, t, look=None):
    b = c.bRepBodies.add(t); b.name = name
    if look: paint(b, look)
    return b
def box(c, name, x0, d0, h0, x1, d1, h1, look=None): return put(c, name, tbox(x0, d0, h0, x1, d1, h1), look)

# ── drawn shapes. A shape is a start point, then: (a, b) a straight line; ("A", mid, end) an arc; ("B", c1, c2, end) a
#    Bézier; ("S", [points…, end]) a smooth curve through the points. It closes itself. `m` places (a, b) in the room. ──
def plane(c, origin, normal):
    i = c.constructionPlanes.createInput(); i.setByPlane(ac.Plane.create(origin, normal)); return c.constructionPlanes.add(i)
def sketch(c, pl):
    s = c.sketches.add(pl); s.isComputeDeferred = True; return s
def draw(s, shape, m):
    pt = lambda p: s.modelToSketchSpace(m(*p)); cur = s.sketchCurves
    first = last = s.sketchPoints.add(pt(shape[0])); p0 = shape[0]; n = len(shape)
    segs = list(shape[1:]); end = lambda g: g if not isinstance(g[0], str) else (g[-1][-1] if g[0] == "S" else g[-1])
    if math.dist(end(segs[-1]), p0) > 1e-6: segs.append(p0)
    for k, g in enumerate(segs):
        e = end(g)
        if math.dist(e, p0) < 1e-6 and k < len(segs) - 1 and not isinstance(g[0], str) and math.dist(e, prev) < 1e-6: continue
        sp = first if k == len(segs) - 1 else s.sketchPoints.add(pt(e))
        if not isinstance(g[0], str): cur.sketchLines.addByTwoPoints(last, sp)
        elif g[0] == "A": cur.sketchArcs.addByThreePoints(last, pt(g[1]), sp)
        elif g[0] == "B": cur.sketchControlPointSplines.add([last, pt(g[1]), pt(g[2]), sp], af.SplineDegrees.SplineDegreeThree)
        else:
            oc = ac.ObjectCollection.create(); oc.add(last)
            for q in g[1][:-1]: oc.add(pt(q))
            oc.add(sp); cur.sketchFittedSplines.add(oc)
        last = sp; prev = e
    s.isComputeDeferred = False
prev = None
def biggest(s):
    ps = [s.profiles.item(i) for i in range(s.profiles.count)]
    if not ps: raise RuntimeError("no closed shape in the sketch")
    return max(ps, key=lambda p: p.areaProperties().area)

def extrude(c, name, shape, m, origin, normal, length, look=None, taper=0):
    """a shape pushed `length` mm along `normal`"""
    pl = plane(c, origin, normal); s = sketch(c, pl); draw(s, shape, m)
    i = c.features.extrudeFeatures.createInput(biggest(s), NEW)
    ext = af.DistanceExtentDefinition.create(ac.ValueInput.createByReal(abs(length) / 10))
    way = af.ExtentDirections.PositiveExtentDirection if length > 0 else af.ExtentDirections.NegativeExtentDirection
    g = s.xDirection.crossProduct(s.yDirection)
    if g.dotProduct(normal) < 0: way = 1 - way
    i.setOneSideExtent(ext, way, ac.ValueInput.createByReal(math.radians(taper)))
    b = c.features.extrudeFeatures.add(i).bodies.item(0); b.name = name
    s.deleteMe(); pl.deleteMe()
    if look: paint(b, look)
    return b

def run_along(c, name, shape, path, up, look=None, closed=False):
    """a moulding: its section `shape` = [(out, up)...] run along `path` = [(x, d, h)...]. Made as a carpenter makes it: one length
    a side, each end sawn on the mitre, then glued. (Fusion's own sweep loses small members at a corner.) `out` is to the right of
    the way the path runs when you look down `up` onto it."""
    P = [W(*p) for p in path]; n = len(P); upv = D(*up); upv.normalize(); whole = None
    segs = [(k, (k + 1) % n) for k in range(n if closed else n - 1)]; T = []
    for a, b in segs: t = P[a].vectorTo(P[b]); t.normalize(); T.append(t)
    BIG = 60.0                                                   # cm: longer than any moulding is wide
    def saw(body, at, t0, t1, end):
        """cut the length going t0 off at the corner where it turns to t1 (end), or the one going t1 where it came from t0"""
        s_ = t0.copy(); s_.add(t1); s_.normalize()               # the saw's plane faces this way
        nrm = s_.copy()
        if not end: nrm.scaleBy(-1)
        u = nrm.crossProduct(upv); u.normalize(); q = nrm.copy(); q.scaleBy(BIG / 2); o = at.copy(); o.translateBy(q)
        tb.booleanOperation(body, tb.createBox(ac.OrientedBoundingBox3D.create(o, nrm, u, BIG, BIG * 4, BIG * 4)), X_)
    for k, (a, b) in enumerate(segs):
        t = T[k]; out = t.crossProduct(upv); out.normalize(); L = P[a].distanceTo(P[b])
        first, last = not closed and k == 0, not closed and k == len(segs) - 1
        e0, e1 = (0 if first else 20.0), (0 if last else 20.0); st = t.copy(); st.scaleBy(-e0); o = P[a].copy(); o.translateBy(st)
        m = lambda x, y: P3(o.x + (out.x * x + upv.x * y) / 10, o.y + (out.y * x + upv.y * y) / 10, o.z + (out.z * x + upv.z * y) / 10)
        b_ = extrude(c, "length", shape, m, o, t, (L + e0 + e1) * 10); body = tb.copy(b_); b_.deleteMe()
        if not first: saw(body, P[a], T[k - 1], t, False)
        if not last: saw(body, P[b], t, T[(k + 1) % len(T)], True)
        if whole is None: whole = body
        else: tb.booleanOperation(whole, body, U)
    return put(c, name, whole, look)

def revolve(c, name, shape, x, d, look=None):
    """a turned thing: its half section [(radius, height)…] spun round the upright at (x, d)"""
    pl = plane(c, W(x, d, 0), D(0, 1, 0)); s = sketch(c, pl); draw(s, shape, lambda r, h: W(x + r, d, h))
    ax = s.sketchCurves.sketchLines.addByTwoPoints(s.modelToSketchSpace(W(x, d, 0)), s.modelToSketchSpace(W(x, d, 100))); ax.isConstruction = True
    i = c.features.revolveFeatures.createInput(biggest(s), ax, NEW); i.setAngleExtent(False, ac.ValueInput.createByReal(2 * math.pi))
    b = c.features.revolveFeatures.add(i).bodies.item(0); b.name = name; s.deleteMe(); pl.deleteMe()
    if look: paint(b, look)
    return b

def join(c, name, *bodies):
    """weld bodies of one component into one"""
    a = bodies[0]; col = ac.ObjectCollection.create(); [col.add(b) for b in bodies[1:]]
    i = c.features.combineFeatures.createInput(a, col); i.operation = af.FeatureOperations.JoinFeatureOperation
    c.features.combineFeatures.add(i); a.name = name; return a

# ── looks: Fusion's own appearances, copied into the design once, recoloured if asked ──
LOOK = {}
def look(des, key, names, rgb=None):
    lib = app.materialLibraries.itemByName("Fusion Appearance Library") or app.materialLibraries.item(0); src = None
    for n in names:
        try: src = lib.appearances.itemByName(n)
        except RuntimeError: src = None
        if src: break
    if not src:
        for i in range(lib.appearances.count):
            a = lib.appearances.item(i)
            if names[0].lower() in a.name.lower(): src = a; break
    if not src: return
    a = des.appearances.addByCopy(src, key)
    if rgb:
        for i in range(a.appearanceProperties.count):
            p = ac.ColorProperty.cast(a.appearanceProperties.item(i))
            if p:
                try: p.value = ac.Color.create(*rgb, 255); break
                except Exception: pass
    LOOK[key] = a
def paint(b, key):
    if key in LOOK: b.appearance = LOOK[key]

def shot(path, eye, target, w=1600, h=1000, up=(0, 0, 1), persp=True, fit=False, ext=None):
    v = app.activeViewport
    for _ in range(2):                                            # twice: the first time Fusion may keep the old kind of camera's zoom
        c = v.camera; c.isSmoothTransition = False
        c.cameraType = ac.CameraTypes.PerspectiveCameraType if persp else ac.CameraTypes.OrthographicCameraType
        c.eye = W(*eye); c.target = W(*target); c.upVector = D(*up)
        if ext: c.viewExtents = ext / 10
        v.camera = c; adsk.doEvents()
    if fit: v.fit()
    v.refresh(); adsk.doEvents(); o = ac.SaveImageFileOptions.create(path); o.width, o.height, o.isBackgroundTransparent, o.isAntiAliased = w, h, True, True; v.saveAsImageFileWithOptions(o)

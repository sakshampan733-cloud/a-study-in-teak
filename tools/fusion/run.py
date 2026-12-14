"""Run a script inside the open Fusion, through the owner's FusionBridge add-in (~/FusionBridge).
  python3 tools/fusion/run.py tools/fusion/vanity.py [more.py …] [KEY=value …]   — several files run as one"""
import json, os, sys, time, uuid
here = os.path.dirname(os.path.abspath(__file__)); R = os.path.expanduser("~/FusionBridge")
st = json.load(open(f"{R}/status.json"))
if not st.get("alive") or time.time() - st["time"] > 20: sys.exit("FusionBridge is off: in Fusion press Shift+S, pick FusionBridge, Run")
files = [a for a in sys.argv[1:] if a.endswith(".py") and "=" not in a]; args = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
src = open(f"{here}/kit.py").read() + f"\nARGS = {args!r}\nROOT = {os.path.dirname(os.path.dirname(here))!r}\n" + "\n".join(open(f).read() for f in files)
name = f"job_{int(time.time())}_{uuid.uuid4().hex[:6]}"; tmp = f"{R}/{name}.tmp"
src = "exec(compile(" + ascii(src) + ", " + ascii(name) + ", 'exec'))\n"          # plain ASCII: the bridge reads with the app's locale
with open(os.open(tmp, os.O_WRONLY | os.O_CREAT, 0o600), "w") as f: f.write(src)
os.replace(tmp, f"{R}/inbox/{name}.py")
t = time.time(); out = f"{R}/outbox/{name}.json"
while not os.path.exists(out):
    if time.time() - t > 850: sys.exit("no answer after 14 minutes")
    time.sleep(0.4)
r = json.load(open(out)); print(r["status"], f"{r['finished'] - r['started']:.1f}s"); print(r.get("stdout", ""), end="")
if r["status"] != "ok": sys.exit(r["traceback"])
if r.get("result") is not None: print(json.dumps(r["result"])[:4000])

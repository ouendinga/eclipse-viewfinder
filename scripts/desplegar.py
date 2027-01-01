#!/usr/bin/env python3
# Publica site/ en Vercel (proyecto eclipse-viewfinder) por su API, sin npx ni CLI. El token, en un fichero 0600:
#   umask 077; ~/projects/bin/secreto tomar vercel 5 /ruta/tok && python3 -I scripts/desplegar.py /ruta/tok site; shred -u /ruta/tok
# Sube cada fichero por su SHA1, crea el despliegue de producción y espera a READY (alias eclipse.alvarosolis.dev).
import hashlib, json, os, sys, time, urllib.request
import subprocess
# 🔴 CI de GitHub en verde para lo que se sube, o no se sube (sistemas/ci-verde; Álvaro, 01-01-2027).
_ci = subprocess.run([os.path.expanduser("~/projects/bin/ci-verde"), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))])
if _ci.returncode != 0:
    sys.exit(_ci.returncode)
tok = open(sys.argv[1]).read().strip(); site = sys.argv[2]
TEAM = "team_NbyJiXBqSgK33eYwKUtcwN63"; PRJ = "prj_slV3glh2FdOfLpqGUQlWm7TJQiE8"
def api(m, p, body=None, headers=None, raw=None):
    h = {"Authorization": "Bearer " + tok}; h.update(headers or {})
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    if body is not None: h["Content-Type"] = "application/json"
    r = urllib.request.Request(f"https://api.vercel.com{p}{'&' if '?' in p else '?'}teamId={TEAM}", data=data, method=m, headers=h)
    with urllib.request.urlopen(r, timeout=120) as f: return json.load(f)
files = []
for n in sorted(os.listdir(site)):
    p = os.path.join(site, n)
    if n.startswith(".") or not os.path.isfile(p): continue
    b = open(p, "rb").read(); sha = hashlib.sha1(b).hexdigest()
    api("POST", "/v2/files", headers={"x-vercel-digest": sha, "Content-Type": "application/octet-stream"}, raw=b)
    files.append({"file": n, "sha": sha, "size": len(b)})
print("subidos", len(files), "ficheros")
d = api("POST", "/v13/deployments", {"name": "eclipse-viewfinder", "project": PRJ, "target": "production",
        "files": files, "projectSettings": {"framework": None}})
for _ in range(60):
    s = api("GET", f"/v13/deployments/{d['id']}")
    if s["readyState"] in ("READY", "ERROR", "CANCELED"): break
    time.sleep(5)
print("estado", s["readyState"], "alias", s.get("alias"))

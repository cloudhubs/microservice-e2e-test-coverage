"""Method coverage against the methods reachable through the public API routes.

Follows the gateway's route list (first match wins) for requests from outside, and each service's
ServiceResolverImpl redirect map plus the URL path for calls between services. Calls inside one
service come from the static analyzer's graph. It is a static estimate; the last line checks that no
method the tests ran is marked unreachable.

Usage: python3 -I tools/reachability_routing.py <system source> <system folder> [run folder ...]
  e.g. python3 -I tools/reachability_routing.py repositories/train-ticket-aitest systems/trainticket-aitest
Without run folders, every test-suites/*/*/runs/run_* folder is used.
"""
import re, sys, os, glob
from collections import defaultdict, deque, Counter

SRC, SYS = sys.argv[1], sys.argv[2]
P = "com.cloudhubs.trainticket."

def norm(name):
    cls, _, m = name.rpartition(".")
    pkg, _, c = cls.rpartition(".")
    if pkg.endswith(".impl"): pkg = pkg[:-5]
    if c.endswith("Impl"): c = c[:-4]
    return f"{pkg}.{c}.{m}"

def strip_comments(t):
    return re.sub(r'("(?:\\.|[^"\\\n])*")|//[^\n]*|/\*.*?\*/', lambda m: m.group(1) or " ", t, flags=re.S)

def block(t, i):                       # text from the brace at i to its partner
    d, j, q = 0, i, False
    while j < len(t):
        ch = t[j]
        if q:
            if ch == "\\": j += 1
            elif ch == '"': q = False
        elif ch == '"': q = True
        elif ch == "{": d += 1
        elif ch == "}":
            d -= 1
            if d == 0: return j + 1
        j += 1
    return len(t)

METHOD = re.compile(r'\b(?:public|private|protected)\s+(?!class|interface|enum|static\s+class)[\w<>\[\], ?.]*?\b(\w+)\s*\([^;{]*?\)\s*(?:throws[\w, .]+)?\{', re.S)

def segs(path):
    return [s for s in path.split("?")[0].split("/") if s]

# gateway routes, in file order (first match wins)
gw = open(os.path.join(SRC, "ts-new-gateway/src/main/resources/application.yml")).read()
gw = "\n".join(l for l in gw.splitlines() if not l.strip().startswith("#"))
routes = []
for target, paths in re.findall(r'uri:\s*lb://([\w-]+)\s*\n\s*predicates:\s*\n\s*-\s*Path=([^\n]+)', gw):
    routes.append((target, [segs(p.strip()) for p in paths.split(",")]))

def route_of(path):
    for target, pats in routes:
        for pat in pats:
            if pat and pat[-1] == "**":
                if path[:len(pat) - 1] == pat[:-1]: return target
            elif path == pat: return target

# controllers, call sites, redirect maps, other entry points
ends = defaultdict(list)   # service -> (verb, segments, method)
calls, listeners, maps = [], set(), {}
for sd in sorted(glob.glob(os.path.join(SRC, "ts-*"))):
    svc = os.path.basename(sd)
    for f in glob.glob(sd + "/src/main/java/**/*.java", recursive=True):
        t = strip_comments(open(f, errors="replace").read())
        pk = re.search(r'\bpackage\s+([\w.]+)\s*;', t)
        if not pk: continue
        cls = f"{pk.group(1)}.{os.path.basename(f)[:-5]}"
        if f.endswith("ServiceResolverImpl.java"):
            maps[svc] = dict(re.findall(r'serviceMap\.put\("([\w-]+)",\s*"([\w-]+)"\)', t))
        head = re.search(r'\bclass\s+\w+', t)
        base = ""
        if head:
            b = re.findall(r'@RequestMapping\s*\(\s*(?:(?:value|path)\s*=\s*)?"([^"]*)"', t[:head.start()])
            base = b[-1] if b else ""
        prev = head.end() if head else 0
        for m in METHOD.finditer(t, prev):
            if m.start() < prev: continue
            end = block(t, m.end() - 1)
            anns = t[max(prev, t.rfind("}", prev, m.start()) + 1, t.rfind(";", prev, m.start()) + 1):m.start()]
            # path variables put braces inside annotations, so look back over the whole gap
            anns = t[prev:m.start()]
            prev = end
            body, me = t[m.end() - 1:end], norm(f"{cls}.{m.group(1)}")
            if re.search(r'@(RabbitListener|RabbitHandler|Scheduled|KafkaListener|EventListener)\b', anns) or m.group(1) == "loadUserByUsername": listeners.add(me)
            if re.search(r"Controll+er", cls):
                for kind, args in re.findall(r'@(Get|Post|Put|Delete|Patch|Request)Mapping\b(?:\s*\(((?:[^()"]|"[^"]*")*)\))?', anns):
                    verb = kind.upper() if kind != "Request" else (re.findall(r'RequestMethod\.(\w+)', args) or ["*"])[0]
                    named = re.search(r'\b(?:value|path)\s*=\s*\{?\s*"([^"]*)"', args)
                    first = re.match(r'\s*\{?\s*"([^"]*)"', args)
                    sub = named.group(1) if named else first.group(1) if first else ""
                    ends[svc].append((verb, segs(base + "/" + sub), me))
            # outgoing calls
            vars_ = {v: n for v, n in re.findall(r'(\w+)\s*=\s*serviceResolver\.getServiceUrl\(\s*"([\w-]+)"\s*\)', body)}
            alias = {v: (n, "") for v, n in vars_.items()}
            skip = []
            for d in re.finditer(r'(\w+)\s*=\s*(\w+)((?:\s*\+\s*"[^"]*")+)\s*;', body):
                if d.group(2) in alias:
                    n, pre = alias[d.group(2)]
                    alias[d.group(1)] = (n, pre + "".join(re.findall(r'"([^"]*)"', d.group(3))))
                    skip.append((d.start(), d.end()))
            uses = []
            for v, (n, pre) in alias.items():
                for u in re.finditer(r'\b' + v + r'\b(?!\s*=)((?:\s*\+\s*(?:"[^"]*"|[\w.]+(?:\([^()]*(?:\([^()]*\))?[^()]*\))?))*)', body):
                    if any(x <= u.start() < y for x, y in skip) or not (u.group(1) or pre): continue
                    uses.append((n, u.end(), (f'"{pre}"' if pre else "") + u.group(1)))
            uses += [(u.group(1), u.end(), u.group(2)) for u in re.finditer(r'getServiceUrl\(\s*"([\w-]+)"\s*\)((?:\s*\+\s*(?:"[^"]*"|[\w.]+(?:\([^()]*\))?))+)', body)]
            for n, at, expr in uses:
                path = "".join(x[1:-1] if x.startswith('"') else "\0" for x in re.findall(r'"[^"]*"|[\w.]+(?:\([^()]*(?:\([^()]*\))?[^()]*\))?', expr))
                vm = re.search(r'HttpMethod\.(\w+)|\b(get|post)For(?:Object|Entity)', body[at:]) or re.search(r'HttpMethod\.(\w+)|\b(get|post)For(?:Object|Entity)', body)
                verb = (vm.group(1) or vm.group(2).upper()) if vm else "*"
                calls.append((svc, me, n, verb, segs(path)))

def match(service, verb, path):
    best, score = [], -1
    for v, pat, me in ends.get(service, []):
        if v not in ("*", verb) and verb != "*": continue
        if len(pat) != len(path): continue
        s = 0
        for a, b in zip(pat, path):
            if a == b: s += 2
            elif a.startswith("{") or "\0" in b: s += 1
            else: break
        else:
            if s > score: best, score = [me], s
            elif s == score: best.append(me)
    return best

# entry points from outside: endpoints whose own service is the first matching route
entries = set(listeners)
for svc, l in ends.items():
    for v, pat, me in l:
        probe = ["x" if s.startswith("{") else s for s in pat]
        if route_of(probe) == svc: entries.add(me)

# calls inside one service come from the existing static graph
def pkg(x): return x[len(P):].split(".")[0] if x.startswith(P) else None
edges = defaultdict(set)
for line in open(SYS + "/static-analysis/output/input.txt"):
    el = [norm(x) for x in line.strip().split(":") if x and "estTemplate" not in x]
    for a, b in zip(el, el[1:]):
        if a != b and pkg(a) == pkg(b): edges[a].add(b)
resolved = unresolved = 0
missing = Counter()
for svc, me, n, verb, path in calls:
    target = maps.get(svc, {}).get(n)
    hit = match(target, verb, path) if target else []
    if hit:
        resolved += 1
        edges[me].update(hit)
    else:
        unresolved += 1
        missing[(n, target, verb, "/".join(path).replace("\0", "{}"))] += 1

def reach(starts):
    seen, q = set(starts), deque(starts)
    while q:
        for m in edges.get(q.popleft(), ()):
            if m not in seen:
                seen.add(m); q.append(m)
    return seen

den = {}
for L in ("controller", "service_impl", "repository"):
    den[L] = {norm(x.strip()) for f in glob.glob(f"{SYS}/static-analysis/methods/*.{L}.txt") for x in open(f) if x.strip()}
alld = set().union(*den.values())
R = reach(entries)
print(f"routes {len(routes)} | endpoints {sum(map(len, ends.values()))} | routable from outside {len(entries - listeners)} | listeners {len(listeners)}")
print(f"call sites {len(calls)} | matched to an endpoint {resolved} | no matching endpoint {unresolved}")
for k, c in missing.most_common(12): print("    no match:", c, k)
print("controller methods: parsed from source", len({me for l in ends.values() for _,_,me in l}), "| in method lists", len(den["controller"]))
print("reachable from the public routes:", {L: len(d & R) for L, d in den.items()}, "total", len(alld & R), "of", len(alld))
runs = sys.argv[3:] or sorted(glob.glob(SYS + "/test-suites/*/*/runs/run_*"))
union = set()
for r in runs:
    exe = {norm(x.strip()) for x in open(r + "/executed_methods_tests_only.txt") if x.strip()} & alld
    union |= exe
    hit = reach(exe & den["controller"]) & alld
    print(f"{os.path.relpath(r, SYS + "/test-suites"):60} run {len(exe):4} | of routable {len(exe & R):4}/{len(alld & R)} = {100*len(exe & R)/len(alld & R):.1f}% | of reachable from hit controllers {len(exe & hit)}/{len(hit)} = {100*len(exe & hit)/len(hit):.1f}% | RUN BUT CALLED UNREACHABLE {len(exe - R)}")
bad = union - R
print("check: methods run in any set but not reachable in this model:", len(bad))
for x in sorted(bad)[:25]: print("     ", x.replace(P, ""))

out = alld - R
names = {".".join(x.split(".")[-2:]) for x in R}
print(f"excluded methods {len(out)} | same Class.method exists in a reachable copy {sum('.'.join(x.split('.')[-2:]) in names for x in out)}")

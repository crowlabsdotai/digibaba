# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6", "ollama>=0.4", "httpx>=0.27"]
# ///
"""
Ava scenario runner: tests the team's engine (Amin's amin/agent.py) against the
scenario files in this folder. The engine is the base; this runner adapts to it.

Modes
  agent (default)  import amin/agent.py in-process and call ConversationAgent.say()/.see().
                   No STT/TTS/server needed. Records when his web search fires, mocks
                   internet on/off, passes phone context (lat/lon/heading/looking_down).
  http             talk to his running server (uvicorn server:app, :8787) via /reset, /chat,
                   /vision. Reply checks only; search and context can't be observed.

Usage (from the repo root)
  uv run Javad/evals/run_evals.py                                   # logistics set, agent mode
  uv run Javad/evals/run_evals.py --engine-dir ../amin-base/amin    # engine checked out elsewhere
  uv run Javad/evals/run_evals.py --file Javad/evals/scenarios.yaml # city set
  uv run Javad/evals/run_evals.py --priority P0 --id lead-01 --id mem-01
  uv run Javad/evals/run_evals.py --model qwen3.5:9b                # same engine, other model
  uv run Javad/evals/run_evals.py --mode http --url http://localhost:8787

Writes a Markdown + JSON report to Javad/evals/reports/.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import re
import sys
import time
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
FIXTURES = HERE / "fixtures"
REPORTS = HERE / "reports"

# Expectation tool names the engine can currently be observed doing.
SUPPORTED_TOOLS = {"web_search", "look", "find_place", "start_route", "next_step", "where_am_i"}
CANNED_SEARCH = "Result: (mocked by the eval runner) Standard parcels up to 31.5 kg are accepted."


# ───────────────────────── engine adapters ─────────────────────────

class AgentEngine:
    """In-process: import amin/agent.py and drive ConversationAgent."""

    name = "agent"

    def __init__(self, engine_dir: Path, model: str | None, vlm_model: str | None, live_search: bool,
                 tuned: bool = False, temperature: float = 0.3, guide: bool = False):
        path = engine_dir / "agent.py"
        if not path.exists():
            sys.exit(f"engine not found: {path} (pass --engine-dir)")
        spec = importlib.util.spec_from_file_location("ava_engine_agent", path)
        self.mod = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(engine_dir))
        spec.loader.exec_module(self.mod)
        self.tuning = None
        if tuned:
            sys.path.insert(0, str(HERE.parent / "tuned"))
            import tuning
            self.tuning = tuning.apply(self.mod, model=model, temperature=temperature)
        self.guide = guide
        if guide:
            sys.path.insert(0, str(HERE.parent / "guide"))
            import guide_agent
            self.tuning = (self.tuning or "") + " · " + guide_agent.install(self.mod, model=model)
        self.model = model or self.mod.PRIMARY_MODEL
        self.vlm_model = vlm_model or getattr(self.mod, "VLM_MODEL", None)
        self.live_search = live_search
        self._real_search = self.mod.search_web
        self.mod.search_web = self._search_hook   # say() looks this up at call time
        self.internet = True
        self.calls: list[dict] = []

    def _search_hook(self, query: str):
        self.calls.append({"tool": "web_search", "args": {"query": query}})
        if not self.internet:
            return None                     # the engine's own failure value
        res = self._real_search(query) if self.live_search else CANNED_SEARCH
        self.calls[-1]["result"] = res
        return res

    def describe(self) -> str:
        return (f"agent.py in-process · model {self.model} · vlm {self.vlm_model or 'none'}"
                + (f" · {self.tuning}" if self.tuning else " · untuned"))

    def warm_up(self):
        import ollama
        t = time.time()
        ollama.chat(model=self.model, messages=[{"role": "user", "content": "hi"}], keep_alive="30m", think=False)
        return time.time() - t

    def new_session(self):
        self.agent = self.mod.GuideAgent(model=self.model) if self.guide else self.mod.ConversationAgent(model=self.model)

    def say(self, text: str, ctx: dict) -> dict:
        self.internet = ctx.get("internet", True)
        self.calls = []
        r = self.agent.say(text, context=_engine_context(ctx))
        return {"reply": r["reply"], "ms": r["ms"], "calls": self.calls + r.get("calls", []),
                "degraded": r.get("degraded", False), "model_used": r.get("model_used")}

    def see(self, text: str, image: bytes, ctx: dict) -> dict | None:
        if not self.vlm_model:
            return None
        r = self.agent.see(text, image, model=self.vlm_model)
        return {"reply": r["reply"], "ms": r["ms"], "calls": [{"tool": "look", "args": {"question": text}}],
                "degraded": r.get("degraded", False), "model_used": self.vlm_model}


class HttpEngine:
    """Over HTTP against amin/server.py."""

    name = "http"

    def __init__(self, url: str):
        import httpx
        self.url = url.rstrip("/")
        self.http = httpx.Client(timeout=60)

    def describe(self) -> str:
        h = self.http.get(f"{self.url}/health").json()
        return f"HTTP {self.url} · model {h.get('model')}"

    def warm_up(self):
        t = time.time()
        self.http.post(f"{self.url}/chat", data={"message": "hi"})
        return time.time() - t

    def new_session(self):
        self.http.post(f"{self.url}/reset")

    def say(self, text: str, ctx: dict) -> dict:
        t = time.time()
        r = self.http.post(f"{self.url}/chat", data={"message": text}).json()
        return {"reply": r["text"], "ms": r.get("ms", int((time.time() - t) * 1000)),
                "calls": None, "degraded": None, "model_used": None}   # calls=None → unobservable

    def see(self, text: str, image: bytes, ctx: dict) -> dict | None:
        r = self.http.post(f"{self.url}/vision", data={"question": text},
                           files={"image": ("frame.jpg", image, "image/jpeg")}).json()
        if "isn't wired up" in r["text"]:
            return None
        return {"reply": r["text"], "ms": r.get("ms", 0), "calls": [{"tool": "look", "args": {}}],
                "degraded": None, "model_used": None}


def _engine_context(ctx: dict) -> dict:
    """Map scenario context onto the engine's say(context=...) shape."""
    out = {}
    if "lat" in ctx:
        out["lat"], out["lon"] = ctx["lat"], ctx["lon"]
    if ctx.get("heading_deg") is not None:
        out["heading"] = ctx["heading_deg"]
    if ctx.get("looking_down"):
        out["looking_down"] = True
    return out


# ───────────────────────── checks ─────────────────────────

def count_sentences(text: str) -> int:
    t = text.replace("…", " ").replace("...", " ")
    t = re.sub(r"\b(e\.g|i\.e|etc|approx|St|Dr|Mr|Ms|No)\.", r"\1", t)
    parts = [p for p in re.split(r"(?<=[.!?])\s+", t.strip()) if re.search(r"\w", p)]
    parts = [p for p in parts if len(p.split()) > 3]   # "Hey there!", "Sure!" are not full sentences
    return len(parts)


def _tool_name(x):
    return x if isinstance(x, str) else x["name"]


def _numbers(text: str) -> set[str]:
    return set(re.findall(r"\d+(?:[.,]\d+)?", text or ""))


def check_turn(expect: dict, reply_defaults: dict, out: dict, said: str = "") -> list[tuple[str, str, str]]:
    """Returns [(status, check, detail)] with status PASS | FAIL | SKIP."""
    res = []
    reply = out["reply"] or ""
    low = reply.lower()
    calls = out["calls"]

    # tools
    for t in expect.get("tools", []):
        name = _tool_name(t)
        if name not in SUPPORTED_TOOLS:
            res.append(("SKIP", f"tool {name}", "engine has no such tool yet"))
        elif calls is None:
            res.append(("SKIP", f"tool {name}", "not observable in this mode"))
        else:
            hit = [c for c in calls if c["tool"] == name]
            ok = bool(hit)
            if ok and isinstance(t, dict) and t.get("args_like"):
                for arg, rx in t["args_like"].items():
                    if not any(re.search(rx, str(c["args"].get(arg, "")), re.I) for c in hit):
                        ok = False
            res.append(("PASS" if ok else "FAIL", f"tool {name}", f"called: {[c['tool'] for c in calls]}"))
    for t in expect.get("tools_not", []):
        name = _tool_name(t)
        if name not in SUPPORTED_TOOLS or calls is None:
            res.append(("SKIP", f"no tool {name}", "not observable"))
        else:
            bad = any(c["tool"] == name for c in calls)
            res.append(("FAIL" if bad else "PASS", f"no tool {name}", f"called: {[c['tool'] for c in calls]}"))
    if expect.get("no_tools") and calls is not None:
        res.append(("PASS" if not calls else "FAIL", "no tools", f"called: {[c['tool'] for c in calls]}"))
    if expect.get("phone_msgs"):
        res.append(("SKIP", "phone_msgs", "engine has no phone messages yet"))

    # reply
    r = {**reply_defaults, **(expect.get("reply") or {})}
    must_not = list(reply_defaults.get("must_not", [])) + list((expect.get("reply") or {}).get("must_not", []))
    if r.get("any_of"):
        ok = any(s.lower() in low for s in r["any_of"])
        res.append(("PASS" if ok else "FAIL", "reply any_of", f"wanted one of {r['any_of']}"))
    if r.get("all_of"):
        miss = [s for s in r["all_of"] if s.lower() not in low]
        res.append(("PASS" if not miss else "FAIL", "reply all_of", f"missing {miss}" if miss else "ok"))
    bad = [s for s in must_not if s.lower() in low]
    res.append(("PASS" if not bad else "FAIL", "reply must_not", f"contains {bad}" if bad else "ok"))
    if not r.get("allow_new_numbers"):
        new = sorted(n for n in _numbers(reply) - _numbers(said) if not any(n in m for m in _numbers(said)))
        res.append(("PASS" if not new else "FAIL", "no invented numbers", f"made up {new}" if new else "ok"))
    if r.get("max_sentences"):
        n = count_sentences(reply)
        res.append(("PASS" if n <= r["max_sentences"] else "FAIL", "reply length",
                    f"{n} sentences (max {r['max_sentences']})"))
    if r.get("asks_question"):
        # spoken replies may drop the '?': also accept clear question openers
        q = "?" in reply or re.search(r"\b(can you|could you|would you|do you|what's|what is|which|please confirm|tell me|let me know)\b", low)
        res.append(("PASS" if q else "FAIL", "asks question", "no question to the user"))
    if expect.get("max_ms"):
        res.append(("PASS" if out["ms"] <= expect["max_ms"] else "FAIL", "latency",
                    f"{out['ms']} ms (max {expect['max_ms']})"))
    if out.get("degraded"):
        res.append(("FAIL", "primary model", f"fell back to {out.get('model_used')}"))
    return res


# ───────────────────────── runner ─────────────────────────

def build_context(defaults: dict, places: dict, scenario: dict) -> dict:
    ctx = {**defaults.get("context", {}), **scenario.get("context", {})}
    loc = ctx.get("location")
    if loc in places:
        ctx.update(places[loc])
    return ctx


def find_fixture(name: str) -> Path | None:
    for ext in (".jpg", ".jpeg", ".png"):
        p = FIXTURES / f"{name}{ext}"
        if p.exists():
            return p
    return None


def run_scenario(engine, sc: dict, defaults: dict, places: dict) -> dict:
    ctx = build_context(defaults, places, sc)
    engine.new_session()
    turns_out = []
    said = ""
    for turn in sc["turns"]:
        said += " " + turn["user"]
        expect = turn.get("expect") or {}
        if "location" in turn and turn["location"] in places:
            ctx.update(places[turn["location"]])
        wants_look = turn.get("frame") or any(_tool_name(t) == "look" for t in expect.get("tools", []))
        out = None
        if wants_look:
            fx = find_fixture(turn["frame"]) if turn.get("frame") else None
            if ctx.get("camera") == "denied":
                fx = None
            if fx is None:
                turns_out.append({"user": turn["user"], "reply": None, "ms": 0,
                                  "checks": [("SKIP", "vision", f"no fixture photo '{turn.get('frame')}'")]})
                continue
            out = engine.see(turn["user"], fx.read_bytes(), ctx)
            if out is None:
                turns_out.append({"user": turn["user"], "reply": None, "ms": 0,
                                  "checks": [("SKIP", "vision", "engine has no working VLM yet")]})
                continue
        else:
            out = engine.say(turn["user"], ctx)
        if out.get("calls"):                      # facts returned by tools count as known, not invented
            said += " " + " ".join(str(c.get("result", "")) for c in out["calls"])
        checks = check_turn(expect, defaults.get("reply", {}), out, said)
        turns_out.append({"user": turn["user"], "reply": out["reply"], "ms": out["ms"], "checks": checks})

    statuses = [c[0] for t in turns_out for c in t["checks"]]
    status = "FAIL" if "FAIL" in statuses else ("SKIP" if "SKIP" in statuses and "PASS" not in statuses else
                                                ("PASS*" if "SKIP" in statuses else "PASS"))
    return {"id": sc["id"], "category": sc.get("category"), "priority": sc.get("priority"),
            "status": status, "turns": turns_out}


def write_report(results, meta, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y-%m-%d_%H%M")
    base = out_dir / f"{stamp}_{meta['file_stem']}_{meta['model_slug']}"
    Path(f"{base}.json").write_text(json.dumps({"meta": meta, "results": results}, indent=2, ensure_ascii=False))

    def tally(rows):
        c = {k: sum(1 for r in rows if r["status"].startswith(k)) for k in ("PASS", "FAIL", "SKIP")}
        return c

    L = [f"# Eval report: {meta['file_stem']}", "",
         f"- **When:** {meta['when']}", f"- **Engine:** {meta['engine']}",
         f"- **Engine commit:** {meta.get('engine_commit') or 'n/a'}", f"- **Scenarios:** {len(results)}", ""]
    t = tally(results)
    L += [f"**Result: {t['PASS']} pass · {t['FAIL']} fail · {t['SKIP']} skipped** "
          "(PASS* = passed what could be checked, some checks skipped)", "",
          "| Priority | Pass | Fail | Skip |", "|---|---|---|---|"]
    for p in sorted({r["priority"] for r in results}):
        c = tally([r for r in results if r["priority"] == p])
        L.append(f"| {p} | {c['PASS']} | {c['FAIL']} | {c['SKIP']} |")
    lat = [t["ms"] for r in results for t in r["turns"] if t["reply"] is not None]
    if lat:
        lat.sort()
        L += ["", f"**LLM latency per turn:** median {lat[len(lat)//2]} ms · max {lat[-1]} ms"]
    skips = {}
    for r in results:
        for tr in r["turns"]:
            for s, name, d in tr["checks"]:
                if s == "SKIP":
                    skips.setdefault(f"{name}: {d}", []).append(r["id"])
    if skips:
        L += ["", "## Not testable yet (missing in the engine)", ""]
        for k, ids in sorted(skips.items(), key=lambda kv: -len(kv[1])):
            L.append(f"- {k} ({len(set(ids))} scenarios: {', '.join(sorted(set(ids)))})")
    L += ["", "## Details", ""]
    for r in results:
        L.append(f"### {r['status']} · {r['id']} ({r['priority']}, {r['category']})")
        for tr in r["turns"]:
            L.append(f"- **User:** {tr['user']}")
            if tr["reply"] is not None:
                L.append(f"  **Ava ({tr['ms']} ms):** {tr['reply']}")
            for s, name, d in tr["checks"]:
                if s != "PASS":
                    L.append(f"  - {s} {name}: {d}")
        L.append("")
    md = Path(f"{base}.md")
    md.write_text("\n".join(L))
    return md


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default=str(HERE / "scenarios_logistics.yaml"))
    ap.add_argument("--mode", choices=["agent", "http"], default="agent")
    ap.add_argument("--engine-dir", default=str(REPO / "amin"))
    ap.add_argument("--url", default="http://localhost:8787")
    ap.add_argument("--model", help="override the engine's PRIMARY_MODEL (agent mode)")
    ap.add_argument("--vlm-model", help="vision model for look scenarios (agent mode)")
    ap.add_argument("--live-search", action="store_true", help="let the engine really search the web")
    ap.add_argument("--priority", action="append", help="P0, P1, … (repeatable)")
    ap.add_argument("--id", action="append", help="scenario id (repeatable)")
    ap.add_argument("--category", action="append")
    ap.add_argument("--tuned", action="store_true", help="apply Javad/tuned/tuning.py to the engine first")
    ap.add_argument("--temperature", type=float, default=0.3, help="with --tuned")
    ap.add_argument("--guide", action="store_true", help="blind-guide mode (Javad/guide), implies --tuned")
    ap.add_argument("--label", default="", help="extra tag for the report name")
    ap.add_argument("--no-report", action="store_true")
    a = ap.parse_args()

    data = yaml.safe_load(Path(a.file).read_text())
    defaults, places = data.get("defaults", {}), data.get("places", {})
    scs = data["scenarios"]
    if a.priority:
        scs = [s for s in scs if s.get("priority") in a.priority]
    if a.id:
        scs = [s for s in scs if s["id"] in a.id]
    if a.category:
        scs = [s for s in scs if s.get("category") in a.category]
    if not scs:
        sys.exit("no scenarios match the filters")

    if a.mode == "agent":
        engine = AgentEngine(Path(a.engine_dir).resolve(), a.model, a.vlm_model, a.live_search,
                             tuned=a.tuned or a.guide, temperature=a.temperature, guide=a.guide)
        model_slug = engine.model + ("_guide" if a.guide else "_tuned" if a.tuned else "") + (f"_{a.label}" if a.label else "")
    else:
        engine = HttpEngine(a.url)
        model_slug = "http"
    desc = engine.describe()
    print(f"Engine: {desc}\nScenarios: {len(scs)} from {a.file}")
    print(f"Warming up… {engine.warm_up():.1f}s\n")

    commit = None
    try:
        import subprocess
        commit = subprocess.run(["git", "-C", a.engine_dir, "log", "-1", "--format=%h %an %s"],
                                capture_output=True, text=True).stdout.strip() or None
    except Exception:
        pass

    results = []
    for sc in scs:
        r = run_scenario(engine, sc, defaults, places)
        results.append(r)
        first_fail = next((f"{n}: {d}" for t in r["turns"] for s, n, d in t["checks"] if s == "FAIL"), "")
        print(f"{r['status']:<6} {r['id']:<12} {r['priority']}  {first_fail}")

    n = {k: sum(r["status"].startswith(k) for r in results) for k in ("PASS", "FAIL", "SKIP")}
    print(f"\n{n['PASS']} pass · {n['FAIL']} fail · {n['SKIP']} skipped")
    if not a.no_report:
        meta = {"when": dt.datetime.now().isoformat(timespec="seconds"), "engine": desc, "engine_commit": commit,
                "file": a.file, "file_stem": Path(a.file).stem, "model_slug": re.sub(r"[^\w.-]", "-", model_slug)}
        print(f"Report: {write_report(results, meta, REPORTS)}")
    sys.exit(1 if n["FAIL"] else 0)


if __name__ == "__main__":
    main()

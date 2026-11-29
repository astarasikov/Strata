"""strata_prompts.py CONFIG OUT SIZE_K [SIZE_K ...]  e.g.  ... cfg.json out.json 32 160

Start the Strata server from CONFIG (a strata-*.json from Strata/terminal/) on :8090 and send one COLD prompt per size
(~SIZE_K*1000 tokens of this repo's own text, a unique first line so no size reuses another's cached prefix),
128 new tokens, greedy, thinking off. Records the server's own timings (prompt/decode tok/s, drafts) and wall time."""
import json, os, subprocess, sys, time, urllib.request
STRATA = "/home/alexander/Documents/workspace/builds/llm/strata/Strata"
sys.path.insert(0, STRATA + "/terminal/tools")
from needle_bench import haystack, CHARS_PER_TOKEN
from ab_engine import wait_ready
cfgp, outp, sizes = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), [int(x) for x in sys.argv[3:]]
cfg = json.load(open(cfgp)); cfg["port"] = 8090
tmp = outp + ".cfg.json"; json.dump(cfg, open(tmp, "w"))
T = STRATA + "/terminal"
proc = subprocess.Popen([T + "/.venv/bin/python", T + "/serve/server.py", "--engine", "strata", "--config", tmp, "--port", "8090"],
                        cwd=T, stdout=open(outp + ".server.out", "w"), stderr=subprocess.STDOUT)
rows = []
try:
    t0 = time.time(); wait_ready(8090, proc); load_s = round(time.time() - t0)
    for k in sizes:
        text = haystack(int(k * 1000 * CHARS_PER_TOKEN))
        GEN = int(os.environ.get("GEN", "128")); THINK = os.environ.get("THINK", "0") == "1"
        LONGQ = "\n\nProduce a numbered list of 200 distinct, detailed test cases for the text above, each 2-3 sentences long. Do not stop before item 200; never summarise or abbreviate."
        body = {"max_tokens": GEN, "temperature": float(os.environ.get("TEMP", "0" if not THINK else "0.6")), "seed": 5, "chat_template_kwargs": {"enable_thinking": THINK}, **({"reasoning_effort": "high"} if THINK else {}),
                "messages": [{"role": "user", "content": f"[run {k}k {time.time():.0f}]\n" + text +
                              (LONGQ if GEN > 512 else "\n\nSummarize in one long paragraph what the text above is about, in detail.")}]}
        t0 = time.time()
        req = urllib.request.Request("http://127.0.0.1:8090/v1/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=3600) as r: o = json.loads(r.read())
        row = {"size_k": k, "load_s": load_s, "wall": round(time.time() - t0, 1), "timings": o.get("timings"),
               "n": o["usage"]["completion_tokens"], "prompt_tokens": o["usage"]["prompt_tokens"],
               "text": (o["choices"][0]["message"].get("content") or "")[:120], "text_sha": __import__("hashlib").sha1((o["choices"][0]["message"].get("content") or "").encode()).hexdigest()[:12]}
        rows.append(row); print(json.dumps(row), flush=True)
        json.dump(rows, open(outp, "w"), indent=1)
        # REPS=N: N follow-up requests on the SAME prefix (prompt cache hit) with a different last question and 256 new tokens:
        # decode tok/s at this depth, measured N times without paying the prefill again (decode alone swings +-15% per request).
        for rep in range(int(os.environ.get("REPS", "0"))):
            body2 = json.loads(json.dumps(body)); body2["max_tokens"] = max(256, GEN)
            q = ["List the main components named in the text.", "Explain, step by step, how the text above could be tested.",
                 "Write a detailed critique of the text above.", "Describe the data flow the text above implies, in detail."][rep % 4]
            body2["messages"][0]["content"] = body["messages"][0]["content"].rsplit("\n\nSummarize" if GEN <= 512 else "\n\nProduce a numbered list", 1)[0] + "\n\n" + q
            t1 = time.time()
            req = urllib.request.Request("http://127.0.0.1:8090/v1/chat/completions", data=json.dumps(body2).encode(),
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=3600) as r: o2 = json.loads(r.read())
            r2 = {"size_k": k, "rep": rep, "wall": round(time.time() - t1, 1), "timings": o2.get("timings"), "n": o2["usage"]["completion_tokens"]}
            rows.append(r2); print(json.dumps(r2), flush=True)
        json.dump(rows, open(outp, "w"), indent=1)
except Exception as e:
    rows.append({"error": repr(e)}); print("ERROR", repr(e), flush=True)
finally:
    json.dump(rows, open(outp, "w"), indent=1)
    proc.terminate()
    try: proc.wait(60)
    except subprocess.TimeoutExpired: proc.kill()

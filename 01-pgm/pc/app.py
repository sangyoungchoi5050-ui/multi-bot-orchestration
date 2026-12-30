"""멀티봇 실행기 PC판: Claude, ChatGPT(OpenAI), Gemini를 골라 쓰는 로컬 프로그램.

표준 라이브러리만 사용합니다. 실행: python app.py
API 키는 이 PC의 홈 폴더(~/.multibot/config.json)에만 저장하고 화면으로 되돌려 보내지 않습니다.
"""
import json, os, re, secrets, sys, threading, urllib.error, urllib.parse, urllib.request, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

if sys.version_info < (3, 8):
    sys.exit("Python 3.8 or newer is required.")
HERE = Path(__file__).resolve().parent
CONF = Path(os.environ.get("MULTIBOT_HOME", Path.home() / ".multibot")) / "config.json"
TOKEN = secrets.token_urlsafe(24)
LOCK = threading.Lock()
TIMEOUT, MAX_ROUNDS = 300, 8
P = {
    "claude": {"name": "Claude", "env": "ANTHROPIC_API_KEY", "base": "https://api.anthropic.com"},
    "openai": {"name": "ChatGPT", "env": "OPENAI_API_KEY", "base": "https://api.openai.com"},
    "gemini": {"name": "Gemini", "env": "GEMINI_API_KEY", "base": "https://generativelanguage.googleapis.com"},
}
CALC_DESC = "Evaluate an arithmetic expression exactly. Always use it for totals, tax and ratios. Example: (1250000*3+400000)*1.1"
CALC_SCHEMA = {"type": "object", "properties": {"expression": {"type": "string"}}, "required": ["expression"]}


class ApiError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code, self.message = code, message


# ---------- settings ----------
def load():
    try:
        c = json.loads(CONF.read_text("utf-8"))
    except (OSError, ValueError):
        c = {}
    return {"keys": c.get("keys") or {}, "main": c.get("main") or {}, "check": c.get("check") or {}}


def save(c):
    CONF.parent.mkdir(parents=True, exist_ok=True)
    tmp = CONF.with_suffix(".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(c, f, indent=1)
    os.replace(tmp, CONF)


def key_of(p):
    k = load()["keys"].get(p) or os.environ.get(P[p]["env"], "")
    if not k:
        raise ApiError("no_key", f"{P[p]['name']} API 키가 없습니다. 'AI 연결'에서 넣어 주세요. / No API key for {P[p]['name']}.")
    return k


# ---------- calculator ----------
def calc(text):
    s = re.sub(r"\s", "", re.sub(r",(?=\d{3})", "", str(text)))
    s = re.sub("[×xX]", "*", s).replace("÷", "/")
    if len(s) > 2000:
        raise ValueError("expression too long")
    i, depth = 0, 0

    def atom():
        nonlocal i, depth
        neg = False
        while s[i:i + 1] == "-":
            neg, i = not neg, i + 1
        if s[i:i + 1] == "(":
            i, depth = i + 1, depth + 1
            if depth > 50:
                raise ValueError("too deep")
            v = add()
            if s[i:i + 1] != ")":
                raise ValueError("unbalanced parentheses")
            i, depth = i + 1, depth - 1
        else:
            m = re.match(r"\d+(\.\d+)?", s[i:])
            if not m:
                raise ValueError("only numbers and + - * / % ( )")
            i, v = i + m.end(), float(m[0])
        if s[i:i + 1] == "%":
            i, v = i + 1, v / 100
        return -v if neg else v

    def mul():
        nonlocal i
        v = atom()
        while s[i:i + 1] in ("*", "/"):
            op, i = s[i], i + 1
            r = atom()
            v = v * r if op == "*" else v / r
        return v

    def add():
        nonlocal i
        v = mul()
        while s[i:i + 1] in ("+", "-"):
            op, i = s[i], i + 1
            r = mul()
            v = v + r if op == "+" else v - r
        return v

    v = round(add(), 6)
    if i < len(s):
        raise ValueError("cannot evaluate")
    return int(v) if v == int(v) else v


def run_calc(args):
    try:
        if isinstance(args, str):
            args = json.loads(args)
        return {"result": calc((args or {}).get("expression", ""))}
    except (ValueError, ZeroDivisionError, OverflowError, AttributeError) as e:
        return {"error": str(e)[:200]}


# ---------- http ----------
def http(p, path, headers, body=None):
    base = os.environ.get("MULTIBOT_BASE_" + p.upper(), P[p]["base"])
    req = urllib.request.Request(base + path, headers={"content-type": "application/json", **headers},
                                 data=None if body is None else json.dumps(body).encode())
    n = P[p]["name"]
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            d = json.loads(e.read()).get("error") or {}
            msg = str(d.get("message", "") if isinstance(d, dict) else d)
        except (ValueError, AttributeError, OSError):
            msg = ""
        msg = re.sub(r"(sk-|AIza|AQ\.)[\w*.-]+", "[key]", msg)[:300]
        if e.code in (401, 403) or "api key" in msg.lower():
            raise ApiError("bad_key", f"{n}: API 키가 틀렸거나 권한이 없습니다. / Wrong API key or no permission. {msg}") from None
        if e.code == 429:
            raise ApiError("quota", f"{n}: 사용 한도 또는 잔액이 부족합니다. / Rate limit or balance reached. {msg}") from None
        raise ApiError("api", f"{n} 오류 {e.code}. {msg}") from None
    except (urllib.error.URLError, OSError) as e:
        why = getattr(e, "reason", e)
        hint = " Mac이면 Python 폴더의 'Install Certificates.command'를 실행하세요." if "CERTIFICATE" in str(why) else ""
        raise ApiError("network", f"{n}에 연결하지 못했습니다 / Cannot connect: {why}.{hint}") from None
    except ValueError:
        raise ApiError("api", f"{n}의 답을 읽지 못했습니다.") from None


def head(p):
    k = key_of(p)
    return {"claude": {"x-api-key": k, "anthropic-version": "2023-06-01"},
            "openai": {"authorization": "Bearer " + k}, "gemini": {"x-goog-api-key": k}}[p]


def models(p):
    h = head(p)
    if p == "claude":
        return [m["id"] for m in http(p, "/v1/models?limit=100", h).get("data", [])]
    if p == "openai":
        d = sorted(http(p, "/v1/models", h).get("data", []), key=lambda m: -(m.get("created") or 0))
        bad = re.compile(r"audio|image|realtime|transcribe|tts|search|instruct|embedding|codex|live|chat-latest")
        return [m["id"] for m in d if re.match(r"gpt-[4-9]|gpt-\d\d|o\d", m["id"]) and not bad.search(m["id"])]
    d = http(p, "/v1beta/models?pageSize=1000", h).get("models", [])
    bad = re.compile(r"image|tts|embedding|live|audio|robotics|computer-use|veo|aqa")
    return [m["name"].split("/")[-1] for m in d
            if "generateContent" in m.get("supportedGenerationMethods", []) and "gemini" in m["name"] and not bad.search(m["name"])]


def pick(p, ids):
    """값과 성능이 중간인 모델을 기본값으로 고른다. 사용자가 언제든 바꿀 수 있다."""
    if p == "claude":
        good = [m for m in ids if "sonnet" in m]
    elif p == "openai":
        good = [m for m in ids if "mini" in m]
    else:
        def ver(m):
            v = re.match(r"gemini-(\d+)(?:\.(\d+))?", m)
            return (int(v[1]), int(v[2] or 0)) if v else (0, 0)
        good = sorted([m for m in ids if "flash" in m and "lite" not in m and "preview" not in m and "latest" not in m], key=ver, reverse=True)
    return (good or ids or [""])[0]


# ---------- one question to one AI ----------
def ask_claude(model, prompt, web, tools):
    msgs, out, src, n = [{"role": "user", "content": prompt}], [], [], 0
    body = {"model": model, "max_tokens": 16000}
    if web:
        body["tools"] = [{"type": "web_search_20250305", "name": "web_search", "max_uses": 5}]
    elif tools:
        body["tools"] = [{"name": "calc", "description": CALC_DESC, "input_schema": CALC_SCHEMA}]
    for _ in range(MAX_ROUNDS):
        r = http("claude", "/v1/messages", head("claude"), {**body, "messages": msgs})
        blocks, stop = r.get("content", []), r.get("stop_reason")
        for b in blocks:
            if b.get("type") == "text":
                out.append(b["text"])
                src += [{"url": c.get("url"), "title": c.get("title")} for c in b.get("citations") or []]
        if stop == "pause_turn":
            msgs = msgs + [{"role": "assistant", "content": blocks}]
        elif stop == "tool_use":
            out = []  # 도구를 쓰기 전의 중간 설명은 결과에 넣지 않는다
            msgs = msgs + [{"role": "assistant", "content": blocks}, {"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": b["id"], "content": json.dumps(run_calc(b.get("input")))}
                for b in blocks if b.get("type") == "tool_use"]}]
        elif stop == "refusal":
            raise ApiError("refused", "Claude가 이 요청에 답하지 않았습니다.")
        else:
            return "".join(out), src, stop == "max_tokens"
    raise ApiError("loop", "Claude가 도구를 너무 많이 불렀습니다.")


def ask_openai(model, prompt, web, tools):
    body, inp, prev = {"model": model}, prompt, None
    if web:
        body.update(tools=[{"type": "web_search"}], store=False)
    elif tools:
        body["tools"] = [{"type": "function", "name": "calc", "description": CALC_DESC,
                          "parameters": {**CALC_SCHEMA, "additionalProperties": False}, "strict": True}]
    else:
        body["store"] = False
    for _ in range(MAX_ROUNDS):
        r = http("openai", "/v1/responses", head("openai"), {**body, "input": inp, **({"previous_response_id": prev} if prev else {})})
        text, src, calls = [], [], []
        for o in r.get("output", []):
            if o.get("type") == "function_call":
                calls.append({"type": "function_call_output", "call_id": o["call_id"], "output": json.dumps(run_calc(o.get("arguments")))})
            for c in (o.get("content") or []) if o.get("type") == "message" else []:
                if c.get("type") == "refusal":
                    raise ApiError("refused", "ChatGPT가 이 요청에 답하지 않았습니다.")
                text.append(c.get("text", ""))
                src += [{"url": a.get("url"), "title": a.get("title")} for a in c.get("annotations") or [] if a.get("type") == "url_citation"]
        if calls:
            inp, prev = calls, r["id"]
            continue
        if r.get("status") == "failed":
            raise ApiError("api", "ChatGPT 오류. " + str((r.get("error") or {}).get("message", ""))[:300])
        return "".join(text), src, r.get("status") == "incomplete"
    raise ApiError("loop", "ChatGPT가 도구를 너무 많이 불렀습니다.")


def ask_gemini(model, prompt, web, tools):
    msgs, body = [{"role": "user", "parts": [{"text": prompt}]}], {}
    if web:
        body["tools"] = [{"google_search": {}}]
    elif tools:
        body["tools"] = [{"functionDeclarations": [{"name": "calc", "description": CALC_DESC, "parameters": CALC_SCHEMA}]}]
    for _ in range(MAX_ROUNDS):
        r = http("gemini", f"/v1beta/models/{urllib.parse.quote(model, safe='')}:generateContent", head("gemini"), {**body, "contents": msgs})
        c = (r.get("candidates") or [{}])[0]
        content, stop = c.get("content") or {}, c.get("finishReason")
        parts = content.get("parts") or []
        calls = [x["functionCall"] for x in parts if "functionCall" in x]
        if calls:  # 받은 내용을 그대로 돌려보내야 생각 서명(thoughtSignature)이 유지된다
            msgs = msgs + [{"role": "model", "parts": parts}, {"role": "user", "parts": [{"functionResponse": {
                **({"id": f["id"]} if f.get("id") else {}), "name": f["name"], "response": run_calc(f.get("args"))}} for f in calls]}]
            continue
        text = "".join(x.get("text", "") for x in parts if not x.get("thought"))
        if not text and (stop not in ("STOP", "MAX_TOKENS", None) or r.get("promptFeedback", {}).get("blockReason")):
            raise ApiError("refused", f"Gemini가 이 요청에 답하지 않았습니다. ({stop or r['promptFeedback']['blockReason']})")
        g = c.get("groundingMetadata") or {}
        src = [{"url": x["web"].get("uri"), "title": x["web"].get("title")} for x in g.get("groundingChunks") or [] if x.get("web")]
        return text, src, stop == "MAX_TOKENS"
    raise ApiError("loop", "Gemini가 도구를 너무 많이 불렀습니다.")


ASK = {"claude": ask_claude, "openai": ask_openai, "gemini": ask_gemini}


def answer(d):
    c = load()
    prompt = d.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ApiError("bad", "빈 요청입니다.")
    who = c["check"] if d.get("check") and c["check"].get("p") else c["main"]
    p, m = who.get("p"), who.get("m")
    if p not in P or not m:
        raise ApiError("no_model", "'AI 연결'에서 쓸 AI와 모델을 먼저 고르세요. / Choose an AI and a model first.")
    text, src, cut = ASK[p](m, prompt, bool(d.get("web")), bool(d.get("tools")))
    seen, uniq = set(), []
    for s in src:
        if s["url"] and s["url"] not in seen:
            seen.add(s["url"])
            uniq.append(s)
    return {"text": text, "truncated": cut, "sources": uniq}


def state():
    c = load()
    return {"providers": [{"id": p, "name": v["name"], "key": bool(c["keys"].get(p) or os.environ.get(v["env"])),
                           "env": not c["keys"].get(p) and bool(os.environ.get(v["env"]))} for p, v in P.items()],
            "main": c["main"], "check": c["check"]}


def api(path, d):
    p = d.get("p")
    if path == "/api/state":
        return state()
    if path == "/api/ask":
        return answer(d)
    if path == "/api/models" and p in P:
        ids = models(p)
        return {"models": ids, "pick": pick(p, ids)}
    with LOCK:
        c = load()
        if path == "/api/key" and p in P:
            k = str(d.get("key", "")).strip()
            if k and not re.fullmatch(r"[\x21-\x7e]{10,500}", k):
                raise ApiError("bad", "API 키 형식이 아닙니다.")
            c["keys"].pop(p, None)
            if k:
                c["keys"][p] = k
        elif path == "/api/config":
            for r in ("main", "check"):
                v = d.get(r) or {}
                c[r] = {"p": v["p"], "m": str(v.get("m", ""))[:200]} if v.get("p") in P else {}
        else:
            raise ApiError("bad", "알 수 없는 요청입니다.")
        save(c)
    return state()


def page(en):
    name = "live.en.html" if en else "live.html"
    f = next((x for x in (HERE / name, HERE.parent / name) if x.exists()), None)
    if not f:
        raise ApiError("bad", name + " 파일이 없습니다.")
    h = f.read_text("utf-8").replace("Claude 호출 ", "AI 호출 ").replace("Claude calls: ", "AI calls: ")
    ui = (HERE / "connect.html").read_text("utf-8").replace("__TOKEN__", TOKEN).replace("__EN__", "true" if en else "false")
    mark = '<p id="note"'
    if h.count(mark) != 1:
        raise ApiError("bad", name + " 파일의 버전이 맞지 않습니다.")
    return h.replace(mark, ui + mark)


class Server(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"  # Windows에서는 같은 포트를 두 번 열지 않게 한다
    daemon_threads = True


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def out(self, code, body, kind):
        b = body.encode()
        self.send_response(code)
        for k, v in (("content-type", kind + "; charset=utf-8"), ("content-length", str(len(b))), ("cache-control", "no-store"),
                     ("x-frame-options", "DENY"), ("x-content-type-options", "nosniff"), ("referrer-policy", "no-referrer")):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(b)

    def local(self):  # 다른 웹사이트가 이 프로그램을 부르지 못하게 한다
        port = self.server.server_address[1]
        return self.headers.get("host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def do_GET(self):
        path = self.path.split("?")[0]
        if not self.local():
            return self.out(403, "forbidden", "text/plain")
        if path not in ("/", "/en"):
            return self.out(404, "not found", "text/plain")
        try:
            self.out(200, page(path == "/en"), "text/html")
        except ApiError as e:
            self.out(500, e.message, "text/plain")

    def do_POST(self):
        if not self.local() or not secrets.compare_digest(self.headers.get("x-multibot", "").encode(), TOKEN.encode()):
            return self.out(403, json.dumps({"error": {"code": "stale", "message": "프로그램이 다시 시작됐습니다. 새로고침하세요. / Reload this page."}}), "application/json")
        try:
            n = int(self.headers.get("content-length") or 0)
            if n > 5_000_000:
                raise ApiError("bad", "자료가 너무 큽니다.")
            d = json.loads(self.rfile.read(n) or b"{}")
            if not isinstance(d, dict):
                raise ValueError
            r = api(self.path, d)
        except ApiError as e:
            r = {"error": {"code": e.code, "message": e.message}}
        except Exception as e:
            r = {"error": {"code": "bad", "message": "내부 오류: " + type(e).__name__}}
        try:
            self.out(200, json.dumps(r, ensure_ascii=False), "application/json")
        except OSError:
            pass  # 사용자가 중지를 누름


def main():
    want = int(os.environ.get("MULTIBOT_PORT", "8790"))
    for port in [want] + ([] if "MULTIBOT_PORT" in os.environ else [*range(8791, 8800), 0]):
        try:
            s = Server(("127.0.0.1", port), H)
            break
        except OSError:
            continue
    else:
        sys.exit("No free port.")
    url = f"http://127.0.0.1:{s.server_address[1]}/"
    print(f"Multi-bot runner: {url}   (English: {url}en)\nClose this window or press Ctrl+C to stop.", flush=True)
    if "--no-browser" not in sys.argv:
        threading.Timer(0.5, webbrowser.open, [url]).start()
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

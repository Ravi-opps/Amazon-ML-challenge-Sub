"""Inference endpoint (standard library only).

Run:  python3 backend/server.py --port 8000

GET  /health  -> {"status": "ok"}
POST /match   -> body:
  {"query": {"entity_id", "business_name", "business_address", "country"},
   "candidates": [{...same fields...}, ...],
   "threshold": 0.6}           # optional
  response: {"query_id": ..., "matches": [{"entity_id": ..., "score": ...}, ...]}
Matches are sorted by descending score. `country` is treated as an open set
of labels and is only used to skip candidates from a different country when
both sides provide one.
"""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    from backend.matcher import score_pair
except ImportError:  # executed as a script
    from matcher import score_pair

DEFAULT_THRESHOLD = 0.6
MAX_BODY = 5_000_000


class BadRequest(ValueError):
    pass


def _record(obj, what):
    if not isinstance(obj, dict) or not obj.get("business_name"):
        raise BadRequest(f"{what} must be an object with a business_name")
    return obj


def run_match(payload):
    if not isinstance(payload, dict):
        raise BadRequest("body must be a JSON object")
    query = _record(payload.get("query"), "query")
    candidates = payload.get("candidates")
    if not isinstance(candidates, list):
        raise BadRequest("candidates must be a list")
    try:
        threshold = float(payload.get("threshold", DEFAULT_THRESHOLD))
    except (TypeError, ValueError):
        raise BadRequest("threshold must be a number")
    qc = str(query.get("country") or "").strip().casefold()
    matches = []
    for i, cand in enumerate(candidates):
        _record(cand, f"candidates[{i}]")
        cc = str(cand.get("country") or "").strip().casefold()
        if qc and cc and qc != cc:
            continue
        score = score_pair(query, cand)
        if score >= threshold:
            matches.append({"entity_id": cand.get("entity_id"), "score": round(score, 4)})
    matches.sort(key=lambda m: -m["score"])
    return {"query_id": query.get("entity_id"), "matches": matches}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"status": "ok"})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/match":
            return self._send(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length <= 0 or length > MAX_BODY:
                raise BadRequest("missing or oversized body")
            try:
                payload = json.loads(self.rfile.read(length))
            except json.JSONDecodeError:
                raise BadRequest("invalid JSON")
            self._send(200, run_match(payload))
        except BadRequest as e:
            self._send(400, {"error": str(e)})

    def log_message(self, *args):
        pass


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8000)
    args = p.parse_args()
    print(f"Serving on http://{args.host}:{args.port}")
    ThreadingHTTPServer((args.host, args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()

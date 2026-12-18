"""Run a real CLI turn against a deterministic local HTTP fixture in a disposable CI job."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CLI = Path(__file__).resolve().parents[1] / "survival.py"


class Fixture(BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if self.path.endswith("/responses"):
            events = [
                ("response.created", {"response": {"id": "resp_123", "status": "in_progress"}}),
                ("response.output_item.done", {"item": {"type": "message", "id": "msg_123",
                    "role": "assistant", "content": [{"type": "output_text", "text": "Ready"}]}}),
                ("response.completed", {"response": {"id": "resp_123", "status": "completed",
                    "output": [], "usage": {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2}}})]
        elif self.path.startswith("/v1/messages"):
            events = [
                ("message_start", {"message": {"id": "msg_123", "type": "message", "role": "assistant",
                    "model": "claude-sonnet-4-5", "content": [], "stop_reason": None,
                    "usage": {"input_tokens": 1, "output_tokens": 0}}}),
                ("content_block_start", {"index": 0, "content_block": {"type": "text", "text": ""}}),
                ("content_block_delta", {"index": 0, "delta": {"type": "text_delta", "text": "Ready"}}),
                ("content_block_stop", {"index": 0}),
                ("message_delta", {"delta": {"stop_reason": "end_turn"}, "usage": {"output_tokens": 1}}),
                ("message_stop", {})]
        else:
            self.send_error(404)
            return
        self.server.turns += 1
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for name, data in events:
            payload = json.dumps(dict(type=name, **data))
            self.wfile.write(f"event: {name}\ndata: {payload}\n\n".encode())


def run(root, client, server):
    repo = root / "work"
    repo.mkdir()
    home = root / "home"
    home.mkdir()
    url = f"http://127.0.0.1:{server.server_port}"
    env = dict(HOME=str(home), PATH=os.environ["PATH"], LANG="C.UTF-8", CI="1")
    def call(*args):
        return subprocess.check_output(args, cwd=repo, env=env, text=True, timeout=65)
    call("git", "init", "-q")
    call("git", "-c", "user.email=test@example.org", "-c", "user.name=Test",
         "commit", "--allow-empty", "-qm", "fixture")
    settings = call(sys.executable, CLI, "hooks", "--client", client)
    if client == "codex":
        config = home / ".codex"
        config.mkdir()
        env["CODEX_HOME"] = str(config)
        (config / "hooks.json").write_text(settings)
        (config / "config.toml").write_text(
            'model_provider="fixture"\nmodel="gpt-5"\n[model_providers.fixture]\n'
            f'name="fixture"\nbase_url="{url}/v1"\nwire_api="responses"\n')
        # Only this generated, reviewed fixture in a fresh temporary CI home.
        command = ["codex", "exec", "--ephemeral", "--dangerously-bypass-hook-trust", "Reply Ready"]
    elif client == "claude":
        env.update(ANTHROPIC_BASE_URL=url, ANTHROPIC_API_KEY="local-fixture-only",
                   CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1")
        command = ["claude", "-p", "--settings", settings, "--model", "claude-sonnet-4-5",
                   "--no-session-persistence", "Reply Ready"]
    else:
        raise ValueError("unknown client")
    print(call(client, "--version"))
    for number in (1, 2):
        (repo / "progress").write_text(str(number))
        call(*command)
        result = json.loads(call(sys.executable, CLI, "summary"))
        if result["status"] != "MATCH" or server.turns < number:
            raise RuntimeError(f"{client}: no capture on turn {number}")
    print(client, "two turns and automatic checkpoints verified")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp, ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as server:
        server.turns = 0
        threading.Thread(target=server.serve_forever, daemon=True).start()
        run(Path(tmp), sys.argv[1], server)

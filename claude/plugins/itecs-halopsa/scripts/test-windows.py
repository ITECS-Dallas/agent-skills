#!/usr/bin/env python3
"""Native package smoke on Windows, macOS or Linux; synthetic credentials only."""

import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import threading
from urllib.parse import urlsplit

# Leave the installed package untouched while importing its discovery helper.
sys.dont_write_bytecode = True
from doctor import discover


def run(command, cwd=None):
    return subprocess.run(command, cwd=cwd, capture_output=True,
                          encoding="utf-8", check=True, timeout=40).stdout.strip()


def exercise_operations(command, config):
    """Call the packaged MCP server against a local, synthetic Halo tenant."""
    data = {
        "/Search": [{"table": "client", "id": 2}, {"table": "ticket", "id": 2}],
        "/Report": {"reports": [{"id": 3, "name": "Billing"}]},
        "/Report/3": {"id": 3, "name": "Billing", "report": {
            "loaded": True, "rows": [{"amount": 10}, {"amount": 20}]}},
        "/Client/2": {"id": 2, "name": "Example"},
        "/Invoice/4": {"id": 4, "lines": [{"id": 11, "ihid": 4, "qty_order": 1, "unit_price": 10}]},
        "/ClientContract/5": {"id": 5, "active": True, "last_modified": "initial"},
        "/RecurringInvoice": {"invoices": []},
        "/Tickets/6": {"id": 6, "is_opportunity": True, "use": "opps", "last_update": "initial",
                       "oppemailaddress": "buyer@example.test", "outcomes": [{"id": 52}]},
        "/Outcome/52": {"id": 52, "buttonname": "Note", "sendemail": 2},
        "/Projects/7": {"id": 7, "status_id": 1},
        "/Status": [{"id": 9, "name": "Closed"}],
    }
    writes = []

    class Fixture(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def respond(self, obj):
            body = json.dumps(obj).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = urlsplit(self.path).path.removeprefix("/api")
            if path not in data:
                return self.send_error(404)
            self.respond(data[path])

        def do_POST(self):
            raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            if self.path == "/token":
                return self.respond({"access_token": "synthetic", "expires_in": 3600})
            path = urlsplit(self.path).path.removeprefix("/api")
            row, = json.loads(raw)
            writes.append(path)
            if path == "/Invoice/updatelines":
                data["/Invoice/4"]["lines"][0].update(row)
            elif path == "/RecurringInvoice" and "id" not in row:
                row["id"] = -8
                data["/RecurringInvoice/-8"] = row
            elif path == "/Actions":
                row.update(id=10, emaildirection="O")
                data["/Actions/10"] = row
            else:
                data[path + "/" + str(row["id"])].update(row)
            self.respond([row])

    with ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as fixture:
        local = "http://127.0.0.1:" + str(fixture.server_port)
        settings = json.loads(config.read_text(encoding="utf-8"))
        settings["servers"][0].update(base_url=local + "/api", token_url=local + "/token")
        config.write_text(json.dumps(settings), encoding="utf-8")
        worker = threading.Thread(target=fixture.serve_forever, daemon=True)
        worker.start()
        try:
            with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  text=True, encoding="utf-8", bufsize=1) as process:
                try:
                    exercise_session(process, writes)
                    assert data["/Invoice/4"]["lines"][0]["qty_order"] == 2
                    assert data["/RecurringInvoice/-8"]["schedule"]["every"] == 2
                    assert data["/ClientContract/5"]["active"] is False
                    assert data["/Actions/10"]["emailto"] == "buyer@example.test"
                    assert data["/Tickets/6"]["oppclosurecategory"] == 0
                    assert data["/Projects/7"]["status_id"] == 9
                finally:
                    process.stdin.close()
                    process.wait(timeout=10)
        finally:
            fixture.shutdown()
            worker.join()


def exercise_session(process, writes):
    sequence = 0

    def rpc(method, params):
        nonlocal sequence
        sequence += 1
        message = {"jsonrpc": "2.0", "method": method, "params": params}
        if not method.startswith("notifications/"):
            message["id"] = sequence
        process.stdin.write(json.dumps(message) + "\n")
        process.stdin.flush()
        if "id" in message:
            for line in process.stdout:
                reply = json.loads(line)
                if reply.get("id") == sequence:
                    if "error" in reply or reply["result"].get("isError"):
                        raise RuntimeError(str(reply))
                    return reply["result"]
            raise RuntimeError("MCP process exited during " + method)

    def call(tool, **args):
        result = rpc("tools/call", {"name": "halopsa." + tool, "arguments": args})
        return result["structuredContent"]

    rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                       "clientInfo": {"name": "synthetic-package-test", "version": "1"}})
    rpc("notifications/initialized", {})
    assert len(call("search", search="example")["result"]["items"]) == 2
    assert call("reports.list", search="Billing")["result"]["items"][0]["id"] == 3
    assert call("reports.run", report_id=3, page_size=1, page_no=2)["rows"] == [{"amount": 20}]
    operations = [
        ("invoices.update", dict(invoice_id=4, reference="edited")),
        ("invoices.update_lines", dict(invoice_id=4, lines=[dict(line_id=11, quantity=2)])),
        ("recurring_invoices.create", dict(client_id=2, name="Monthly", disabled=True,
            lines=[dict(description="Storage", quantity=1, unit_price=10)], schedule=dict(period=2))),
        ("recurring_invoices.update", dict(recurring_invoice_id=-8, schedule=dict(every=2))),
        ("contracts.close", dict(contract_id=5, status_id=4, expected_last_modified="initial",
                                 end_date="2026-12-12T00:00:00Z")),
        ("ticket_actions.send_email", dict(ticket_id=6, opportunity_contact=True, outcome_id=52,
            subject="Fixture", body="Fixture only", expected_last_update="initial")),
        ("opportunities.close", dict(ticket_id=6, closed_status_id=9, closure_category_id=0,
                                     expected_last_update="initial")),
        ("projects.update_status", dict(project_id=7, expected_current_status_id=1, new_status_id=9)),
    ]
    for index, (name, args) in enumerate(operations):
        response = call(name, **args)
        preview = response.get("operation", response)["preview"]
        assert not preview["write_attempted"] and len(writes) == index, name
        response = call(name, confirm=True, **args)
        result = response.get("operation", response)["result"]
        assert result["readback"]["verified"] and len(writes) == index + 1, (name, result)


def main():
    native_os = "windows" if os.name == "nt" else "darwin" if platform.system() == "Darwin" else "linux"
    profile_variable = "USERPROFILE" if native_os == "windows" else "HOME"
    root = Path(__file__).resolve().parents[1]
    manifest = json.loads((root / "BUILD-MANIFEST.json").read_text(encoding="utf-8"))
    server = json.loads((root / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]["halopsa"]
    launcher = server['command'].replace('${CLAUDE_PLUGIN_ROOT}', str(root))
    if launcher.startswith('./'):
        launcher = str(root / launcher[2:])
    runtime_mode = (root / "runtime-mode").read_text(encoding="utf-8").strip()
    if runtime_mode == "bundled":
        for row in manifest["binaries"]:
            if hashlib.sha256((root / row["path"]).read_bytes()).hexdigest() != row["sha256"]:
                raise RuntimeError("Binary hash mismatch: " + row["path"])
    previous = {key: os.environ.get(key) for key in (profile_variable, "HALOPSA_MCP_CONFIG")}
    try:
        with tempfile.TemporaryDirectory(prefix="Atlas Zoë Tech ") as temp:
            scratch = Path(temp)
            profile = scratch / "Native profile"
            config = profile / ".codex/halopsa-mcp/config.json"
            config.parent.mkdir(parents=True)
            # Go executes a native program and arguments, including a spaced Python path.
            credential = [sys.executable, "-c", "print('synthetic-package-test')"]
            config.write_text(json.dumps({"servers": [{
                "id": "native-fixture", "name": "Native fixture",
                "base_url": "https://127.0.0.1:1/api", "token_url": "https://127.0.0.1:1/token",
                "client_id_command": credential, "client_secret_command": credential,
                "scope_command": [sys.executable, "-c", "print('read:tickets edit:tickets')"],
            }]}), encoding="utf-8")
            os.environ[profile_variable] = str(profile)
            os.environ.pop("HALOPSA_MCP_CONFIG", None)
            # Match the host's shipped stdio invocation, including an absolute Claude plugin path.
            args = [arg.replace("${CLAUDE_PLUGIN_ROOT}", str(root)) for arg in server["args"]]
            previous_cwd = Path.cwd()
            try:
                os.chdir(root / server["cwd"] if "cwd" in server else scratch)
                command = [launcher, *args]
                version = run(command + ["-version"])
                if version != "halopsa-mcp " + manifest["version"]:
                    raise RuntimeError("Launcher version mismatch: " + version)
                expected = sorted(manifest["tools"])
                if discover(command, 30) != expected:
                    raise RuntimeError("Default profile config discovery mismatch")
                override = scratch / "override config.json"
                shutil.copy2(config, override)
                config.unlink()
                os.environ["HALOPSA_MCP_CONFIG"] = str(override)
                if discover(command, 30) != expected:
                    raise RuntimeError("Explicit config override discovery mismatch")
                exercise_operations(command, override)
            finally:
                os.chdir(previous_cwd)
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    print(json.dumps({"result": "passed", "platform": platform.platform(),
                      "python_arch": platform.machine(), "launcher": "native dispatcher",
                      "mcp_host": "codex" if "cwd" in server else "claude",
                      "connector_version": manifest["version"], "tools": len(expected),
                      "config_cases": [profile_variable, "HALOPSA_MCP_CONFIG"],
                      "synthetic_operations": "passed", "live_credentials_tested": False, "live_halo_requests": False}, indent=2))


if __name__ == "__main__":
    main()

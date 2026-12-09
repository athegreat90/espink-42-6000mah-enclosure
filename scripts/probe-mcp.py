"""Cross-check the battery nominal envelope using the existing private OpenSCAD MCP."""

import json
import os
import subprocess
from pathlib import Path
from uuid import uuid4

import numpy as np
import trimesh

from cad.geometry import ROOT, values


def main():
    base = Path(os.environ.get("CAD_ENVIRONMENT", ROOT.parent / "ai-cad-environment")).resolve()
    exe = base / "scripts/openscad-mcp-stdio.sh"
    path = base / "build/mcp-tool" / f"espink-envelope-{uuid4().hex}.stl"
    dimensions = values()["cell_size"]
    with subprocess.Popen(
        [str(exe)],
        text=True,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    ) as proc:

        def request(method, params=None, key=None):
            data = {"jsonrpc": "2.0", "method": method}
            if params is not None:
                data["params"] = params
            if key is not None:
                data["id"] = key
            proc.stdin.write(json.dumps(data) + "\n")
            proc.stdin.flush()
            if key is not None:
                for line in proc.stdout:
                    event = json.loads(line)
                    if event.get("id") == key:
                        return event["result"]
                raise ValueError(f"No response to {method}")
            return None

        def invoke(name, arguments, key):
            result = request("tools/call", {"name": name, "arguments": arguments}, key)
            if result.get("isError"):
                raise ValueError(f"OpenSCAD server failed: {name}")
            return result.get("structuredContent") or json.loads(result["content"][0]["text"])

        try:
            init = request(
                "initialize",
                {
                    "protocolVersion": "2025-11-25",
                    "capabilities": {},
                    "clientInfo": {"name": "espink-fit-check", "version": "0.1.0"},
                },
                1,
            )
            request("notifications/initialized")
            tools = request("tools/list", {}, 2)["tools"]
            check = invoke("check_openscad", {}, 3)
            args = {
                "scad_content": f"cube({dimensions});",
                "output_format": "stl",
                "output_path": str(path),
            }
            export = invoke("export_model", args, 4)
            assert export["success"] and check["installed"]
            with path.open("rb") as stream:
                mesh = trimesh.load(stream, file_type="stl", force="mesh")
            assert mesh.is_volume and np.allclose(mesh.extents, dimensions)
            proof = {
                "server": init["serverInfo"]["name"],
                "protocol": init["protocolVersion"],
                "transport": "stdio, standalone project-local client",
                "discovered_tool_count": len(tools),
                "tools_called": ["check_openscad", "export_model"],
                "openscad_version": check["version"],
                "independent_battery_envelope_mm": mesh.extents.tolist(),
                "watertight": bool(mesh.is_watertight),
            }
            (ROOT / "reports/mcp-check.json").write_text(json.dumps(proof, indent=2) + "\n")
            print("OpenSCAD MCP battery reference cross-check passed")
        finally:
            proc.terminate()
            proc.wait(timeout=5)
            path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()

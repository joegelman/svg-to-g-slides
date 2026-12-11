#!/usr/bin/env python3
"""Run the site locally for the MCP tests, with Drive upload stubbed (no Google credentials needed).

    python3 mcp/test/serve_site.py [port]     # then SVGSLIDES_URL=http://127.0.0.1:<port>
"""
import os, sys
from pathlib import Path
CLOUD = Path(__file__).resolve().parents[2] / "cloud"
os.chdir(CLOUD)
sys.path[:0] = [str(CLOUD), str(CLOUD.parent)]
import drive  # noqa: E402
drive.upload_and_share = lambda p, email=None: f"https://drive.google.com/file/d/STUB-{Path(p).name}/view"
import uvicorn  # noqa: E402
import main  # noqa: E402
uvicorn.run(main.app, host="127.0.0.1", port=int(sys.argv[1]) if len(sys.argv) > 1 else 8080, log_level="warning")

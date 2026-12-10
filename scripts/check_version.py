from pathlib import Path
import re
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from main import app, VERSION
assert re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", VERSION)
assert app.openapi()["info"]["version"] == VERSION
assert re.search(r"^## \[" + re.escape(VERSION) + r"\] - \d{4}-\d{2}-\d{2}$", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), re.M)
print(f"Version {VERSION} matches OpenAPI and CHANGELOG.")

"""Add the choice of rules to the control panel page (after meta.py)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
page = json.loads((ROOT / "controlpanel.json").read_text(encoding="utf-8"))
form = next(b for b in page["blocks"] if b["type"] == "form")
form["fields"] = [f for f in form["fields"] if f["name"] != "rules"]
form["fields"].append({"name": "rules", "label": "checkers.rules_label", "type": "select", "default": "continental",
                       "options": [{"value": v, "label": f"checkers.rules_{v}"} for v in ("continental", "english")]})
(ROOT / "controlpanel.json").write_text(json.dumps(page, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
for folder in (ROOT / "locale").iterdir():
    f = folder / "checkers.json"
    if not f.exists():
        continue
    w = json.loads(f.read_text(encoding="utf-8"))
    texts = json.loads((folder / "controlpanel.json").read_text(encoding="utf-8"))
    texts["checkers.rules_label"] = w["cp_rules"]["label"]
    for v in ("continental", "english"):
        texts[f"checkers.rules_{v}"] = w["cp_rules"][v]
    (folder / "controlpanel.json").write_text(json.dumps(texts, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print("rules field added")

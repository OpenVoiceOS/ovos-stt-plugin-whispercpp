#!/usr/bin/env python3
"""Compare README.md and docs/ with the plugin source. Standard library only."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = "ovos-stt-plugin-whispercpp"
LEADERS = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE", "nl-NL", "da-DK",
           "kab", "hi-IN", "bn-IN", "mwr"]
# commands that need a model, a network or a server
NOT_RUN = {
    'uv pip install ovos-stt-plugin-whispercpp': "needs the network",
    'uv pip install --prerelease=allow ovos-stt-http-server ovos-stt-plugin-whispercpp': "needs the network",
    'ovos-stt-server --engine ovos-stt-plugin-whispercpp': "needs a model and a server",
    "curl --data-binary @speech.raw 'http://localhost:8080/stt?lang=en&sample_rate=16000&sample_width=2'": "needs a server",
    "sed -n '/LANGUAGES = {/,/}/p' ovos_stt_plugin_whispercpp/__init__.py": "prints a part of the source",
}

errors = []


def check(what, documented, source):
    print(f"compared {what}: {len(source)} item(s)")
    if documented != source:
        errors.append(f"{what}: pages say {documented!r}, source says {source!r}")


def rows(page, first_header):
    """Cells of the table of `page` whose first header cell is `first_header`."""
    out, inside = [], False
    for line in (ROOT / page).read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|"):
            inside = False
        elif cells[0] == first_header:
            inside = True
        elif inside and not set(cells[0]) <= {"-"}:
            out.append(cells)
    return out


def code(cell):
    return cell.strip("`")


tree = ast.parse((ROOT / "ovos_stt_plugin_whispercpp/__init__.py").read_text(encoding="utf-8"))
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "WhispercppSTT")
attrs = {n.targets[0].id: ast.literal_eval(n.value) for n in cls.body if isinstance(n, ast.Assign)}
models, languages = attrs["MODELS"], attrs["LANGUAGES"]

check("model names", [code(r[0]) for r in rows("docs/models.md", "Model") if len(r) == 2], list(models))
check("english-only models", [code(r[0]) for r in rows("docs/models.md", "Model")
                              if r[1:] == ["English only"]], [m for m in models if m.endswith(".en")])

init = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "__init__")
keys = [n.args[0].value for n in ast.walk(init)
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "self.config.get"]
default = next(n.body[0].value.value for n in ast.walk(init)
               if isinstance(n, ast.If) and ast.unparse(n.test) == "not model")
key_rows = rows("README.md", "Key")
# `lang` comes from the STT base class of ovos-plugin-manager
check("configuration keys", [code(r[0]) for r in key_rows], keys + ["lang"])
check("default model", [code(r[1]) for r in key_rows if code(r[0]) == "model"], [default])

engine = next(n for n in ast.walk(init) if isinstance(n, ast.Call) and ast.unparse(n.func) == "WhisperEngine")
settings = {k.arg: ast.literal_eval(k.value) for k in engine.keywords}
check("engine settings",
      {code(r[0]): ast.literal_eval(code(r[1])) for r in rows("docs/models.md", "Setting")}, settings)

presets = next(n.value for n in tree.body
               if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "WhispercppSTTConfig")
source_presets = []
for item in presets.value.elts:
    entry = dict(zip([k.value for k in item.keys], item.values))
    meta = dict(zip([k.value for k in entry["meta"].keys], entry["meta"].values))
    name = meta["display_name"]
    name = "".join(v.value for v in name.values) if isinstance(name, ast.JoinedStr) else name.value
    source_presets.append([entry["model"].value, name, str(meta["priority"].value),
                           "yes" if meta["offline"].value else "no"])
check("presets", [[code(r[0])] + r[1:] for r in rows("docs/models.md", "Model") if len(r) == 4], source_presets)

table = []
for tag in LEADERS:
    short = tag.lower().split("-")[0]
    table.append([tag, short, languages.get(short, "no entry")])
check("leader languages", [[r[0], code(r[1]), r[2]] for r in rows("docs/languages.md", "Tag")], table)

counts = []
for page in ("docs/models.md", "docs/languages.md"):
    counts += re.findall(r"\b(\d+) (?:language )?codes\b", (ROOT / page).read_text(encoding="utf-8"))
check("language code count", counts, [str(len(languages))] * 2)

project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
pages = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
text = {p: p.read_text(encoding="utf-8") for p in pages}
check("plugin entry point", [PLUGIN], list(project["entry-points"]["opm.stt"]))
check("preset entry point", [PLUGIN + ".config"], list(project["entry-points"]["opm.stt.config"]))
pin = next(d for d in project["dependencies"] if d.startswith("ovos-plugin-manager"))
check("plugin manager requirement", re.findall(r"`(ovos-plugin-manager>=[^`]+)`", text[ROOT / "README.md"]), [pin])

for page, body in text.items():
    for lang, block in re.findall(r"^```(\w+)\n(.*?)^```", body, re.S | re.M):
        if lang == "json":
            stt = json.loads(block)["stt"]
            if stt["module"] != PLUGIN or PLUGIN not in stt:
                errors.append(f"{page.name}: json block does not configure {PLUGIN}")
        elif lang == "python":
            for node in ast.walk(ast.parse(block)):
                if isinstance(node, ast.ImportFrom) and node.module == "ovos_stt_plugin_whispercpp":
                    if [a.name for a in node.names] != [cls.name]:
                        errors.append(f"{page.name}: wrong import from the plugin")
            print(f"NOT_RUN {page.name}: python example (needs the package and a model)")
        elif lang == "bash":
            for command in block.strip().splitlines():
                if command in NOT_RUN:
                    print(f"NOT_RUN {page.name}: {command} ({NOT_RUN[command]})")
                else:
                    errors.append(f"{page.name}: unlisted command: {command}")
    for path in re.findall(r'AudioFile\("(test/[^"]+)"\)', body):
        if not (ROOT / path).is_file():
            errors.append(f"{page.name}: missing file {path}")

for error in errors:
    print("DIFF", error)
print(f"pages: {len(pages)}, differences: {len(errors)}")
sys.exit(1 if errors else 0)

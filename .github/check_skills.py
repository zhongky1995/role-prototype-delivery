"""Check the published files from the repository root. Requires PyYAML only in CI."""
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit

import yaml

SKILLS = {
    "role-prototype-delivery": Path("."),
    "product-manager-architect": Path("skills/product-manager-architect"),
}
# Report locations only. Never copy the suspected value into public logs.
SENSITIVE = {
    "home path": r"(?:/(?:Users|home)/[^/\s]+/|[A-Z]:[\\/]Users[\\/])",
    "email": r"[\w.+-]+@[\w.-]+\.[a-z]{2,}",
    "phone or ID": r"(?<!\d)(?:1[3-9]\d{9}|\d{17}[\dX])(?!\d)",
    "private link": r"(?:thread|file)://|https?://[\w.-]+\.(?:feishu\.cn|larksuite\.com)/",
    "credential": r"\b(?:gh[pousr]_|github_pat_|sk-|xox[baprs]-)[\w-]{16,}|AKIA[A-Z0-9]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "secret value": r"""(?:api[_-]?key|password|secret|access[_-]?token)["']?\s*[:=]\s*["']?[\w./+-]{8,}|Bearer\s+[\w.-]{12,}""",
}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def mapping(text, path):
    try:
        value = yaml.safe_load(text)
    except yaml.YAMLError:
        raise SystemExit(f"{path}: invalid YAML") from None
    require(isinstance(value, dict), f"{path}: expected a YAML mapping")
    return value


def check_skill(name, folder):
    path = folder / "SKILL.md"
    source = texts.get(path, "")
    match = re.fullmatch(r"---\n(.+?)\n---\n(.+)", source, re.S)
    require(match and match[2].strip(), f"{path}: missing front matter or body")
    meta = mapping(match[1], path)
    desc = meta.get("description")
    require(meta.get("name") == name, f"{path}: expected name {name}")
    require(isinstance(desc, str) and 0 < len(desc.strip()) <= 1024, f"{path}: invalid description")
    agent = folder / "agents/openai.yaml"
    ui = mapping(texts.get(agent, ""), agent).get("interface")
    require(isinstance(ui, dict), f"{agent}: missing interface")
    for field in ("display_name", "short_description", "default_prompt"):
        require(isinstance(ui.get(field), str) and ui[field].strip(), f"{agent}: missing {field}")
    require(re.search(r"\$" + re.escape(name) + r"(?![\w-])", ui["default_prompt"]), f"{agent}: wrong skill prompt")
    refs = set(re.findall(r"\$([a-z][a-z0-9]*(?:-[a-z0-9]+)+)\b", source))
    require(refs - {name} == set(SKILLS) - {name}, f"{path}: check skill references")


def check_links(path, source):
    for match in re.finditer(r"\]\(([^)]*)\)", source):
        link = match[1].strip()
        location = f"{path}:{source.count(chr(10), 0, match.start()) + 1}"
        url = urlsplit(link)
        if url.scheme in ("https", "http", "mailto"):
            continue
        require(link and not url.scheme and not url.netloc, f"{location}: invalid local link")
        target = path.parent / unquote(url.path) if url.path else path
        require(target in texts or target in dirs, f"{location}: missing local link target")
        if url.fragment and target.suffix == ".md":
            headings = re.findall(r"^#{1,6}\s+(.+)$", texts[target], re.M)
            anchors = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
            require(unquote(url.fragment) in anchors, f"{location}: missing heading in {target}")


files = subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0")
texts = {}
for path in (Path(f) for f in files if f):
    require(path.is_file() and not path.is_symlink(), f"{path}: expected a regular file")
    content = path.read_text(encoding="utf-8", errors="replace")
    for label, pattern in SENSITIVE.items():
        hit = re.search(pattern, content, re.I)
        if hit:
            line = content.count("\n", 0, hit.start()) + 1
            raise SystemExit(f"{path}:{line}: possible {label}")
    texts[path] = content

dirs = {parent for path in texts for parent in path.parents}
for name, folder in SKILLS.items():
    check_skill(name, folder)
for path, source in texts.items():
    if path.suffix == ".md":
        check_links(path, source)
print(f"Checked {len(SKILLS)} skill(s), local links and {len(texts)} tracked files.")


# Exercise the CLI against the same example that readers copy from the guide.
with TemporaryDirectory() as temp:
    output = Path(temp) / "map.json"
    cli = [sys.executable, "scripts/prototype_manifest.py"]
    subprocess.run([*cli, "init", "--title", "Demo", "--role", "owner=Owner", "--output", output], check=True)
    check = [*cli, "check", output]
    empty = subprocess.run(check, capture_output=True, text=True)
    require(empty.returncode == 1 and "unfilled scaffold" in empty.stderr, "Empty map should fail")

    guide = texts[Path("references/manifest-tools.md")]
    example = json.loads(guide.split("```json\n", 1)[1].split("```", 1)[0])
    output.write_text(json.dumps(example))
    subprocess.run(check, check=True)
    example["journeys"][0]["steps"][0]["page"] = "missing-page"
    output.write_text(json.dumps(example))
    broken = subprocess.run(check, capture_output=True, text=True)
    require(broken.returncode == 1 and "unknown page" in broken.stderr, "Broken page reference should fail")
    print("Manifest CLI passed the example and rejected both invalid maps.")

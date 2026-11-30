#!/usr/bin/env python3
"""Checks the themes in themes/ the way iSekur reads them, and keeps index.json and the README table in step.

  python3 check.py          check everything (CI runs this; exit 1 on any error)
  python3 check.py --fix    write each theme's sha256 (and a missing "added" date) into index.json and refresh the table in README.md
"""
import datetime, glob, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
THEMES = os.path.join(HERE, "themes")
MAX_BYTES = 16 * 1024
SECTIONS = {"colors", "nicks", "layout"}
ELEMENTS = set("""default topic tabbar tab_active tab_server tab_home tab_msg tab_hilight tab_data tab_quiet tab_quiet_act
status status_hi status_info status_ok status_warn status_high status_crit status_bat input input_prompt set_key set_value
timestamp separator nicklist nicklist_title nicklist_border nicklist_op nicklist_voice msg_self marker hilight note
hilight_text hilight_line join part quit notice action info event error menu menu_border menu_sel link plugin""".split())
ATTRS = {"bold", "italic", "underline", "reverse", "dim"}
NAMES = {"black", "red", "green", "yellow", "blue", "magenta", "cyan", "white", "grey", "gray", "orange", "pink", "purple", "brightwhite"}
LAYOUT_VALUES = {  # key -> allowed values (None: any text, "int": a whole number)
    "nicklist": {"on", "off"}, "nicklist_width": "int", "tab_bar_width": "int", "nick_width": "int",
    "nick_brackets": None, "event_marker": None, "separator": None, "timestamp": None, "font": None,
    "window": {"mac", "win95"}, "mirc_colors": {"on", "off"},
}
# the shipped themes (installed with iSekur); a theme here can't take their name
SHIPPED = set("""ayu ayu-light catppuccin-latte catppuccin-mocha contrast-dark contrast-light dawn dayfox default dracula dusk ember
everforest everforest-light fog github-dark github-light gruvbox gruvbox-light kanagawa kanagawa-lotus light-owl material
material-lighter midnight mirc mirc-dark mono mono-light moss neon night-owl nightfox nocolor nord nord-light one-light onedark
paper rose-pine rose-pine-dawn sage solarized solarized-light tokyonight tokyonight-day""".split())


def rgb(s):
    """The loader's parse_color, as a tuple or None (default). Raises ValueError for anything it would not read."""
    if s == "default":
        return None
    if re.fullmatch(r"#[0-9a-fA-F]{6}", s):
        return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
    if re.fullmatch(r"\d{1,3}", s) and int(s) <= 255:
        return None  # 0-255 (xterm): fine, no contrast check
    if s in NAMES:
        return None
    raise ValueError(f"'{s}' is not a color (#rrggbb, 0-255, a name like red, or default)")


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = c
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def parse_ini(text):
    """Same rules as iSekur's ini_parse: # or ; lines are comments, ' ;' ends a value."""
    sec, out = None, {}
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line[0] in "#;":
            continue
        if line.startswith("["):
            if not line.endswith("]"):
                raise ValueError(f"line {n}: section name needs a closing ]")
            sec = line[1:-1].strip()
            out.setdefault(sec, {})
            continue
        if "=" not in line:
            raise ValueError(f"line {n}: expected key = value")
        if sec is None:
            raise ValueError(f"line {n}: key outside a [section]")
        k, _, v = line.partition("=")
        v = re.split(r"\s;", v, maxsplit=1)[0].strip() if re.search(r"\s;", v) else v.strip()
        out[sec][k.strip()] = (v, n)
    return out


def check_theme(path):
    errs, warns = [], []
    name = os.path.basename(path)[:-6]
    data = open(path, "rb").read()
    if len(data) > MAX_BYTES:
        return [f"larger than {MAX_BYTES // 1024} KB"], []
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,39}", name):
        errs.append("file name: lowercase letters, digits and dashes only, 2 to 40 characters")
    if name in SHIPPED:
        errs.append(f"'{name}' is a name iSekur ships; choose another")
    try:
        ini = parse_ini(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as e:
        return errs + [str(e)], warns
    for sec in ini:
        if sec not in SECTIONS:
            errs.append(f"unknown section [{sec}] (use colors, nicks, layout)")
    colors = ini.get("colors", {})
    fg_bg = {}
    if not colors:
        errs.append("no [colors] section")
    for k, (v, n) in colors.items():
        if k not in ELEMENTS:
            errs.append(f"line {n}: [colors] {k} is not a key iSekur reads")
            continue
        cols, bad = [], []
        for tok in v.split():
            if tok in ATTRS:
                continue
            try:
                cols.append((tok, rgb(tok)))
            except ValueError as e:
                bad.append(f"line {n}: [colors] {k}: {e}")
        errs += bad
        if len(cols) > 2:
            errs.append(f"line {n}: [colors] {k}: at most two colors (text and background), then attributes")
        if not bad and cols:
            fg_bg[k] = (cols[0][1], cols[1][1] if len(cols) > 1 else None)
    if "default" not in colors:
        errs.append("[colors] default is required (the text every other element falls back to)")
    if "default" in fg_bg:
        fg, bg = fg_bg["default"]
        if fg is not None and bg is not None:
            r = ratio(fg, bg)
            if r < 4.5:
                errs.append(f"[colors] default text on its background is {r:.1f}:1, needs 4.5:1 to read")
    for tok in ini.get("nicks", {}).get("palette", ("", 0))[0].split():
        try:
            rgb(tok)
        except ValueError as e:
            errs.append(f"[nicks] palette: {e}")
    pal = ini.get("nicks", {}).get("palette", ("", 0))[0].split()
    if len(pal) > 16:
        errs.append("[nicks] palette: at most 16 colors")
    for k, (v, n) in ini.get("layout", {}).items():
        if k not in LAYOUT_VALUES:
            errs.append(f"line {n}: [layout] {k} is not a key iSekur reads")
            continue
        allowed = LAYOUT_VALUES[k]
        if allowed == "int":
            if not re.fullmatch(r"\d{1,3}", v):
                errs.append(f"line {n}: [layout] {k} must be a whole number")
        elif allowed and v not in allowed:
            errs.append(f"line {n}: [layout] {k} must be one of {', '.join(sorted(allowed))}")
    return errs, warns


def added_on(path):
    """The day the file entered this repo (its first commit); today for one not committed yet."""
    log = subprocess.run(["git", "-C", HERE, "log", "--diff-filter=A", "--format=%as", "--", path], capture_output=True, text=True).stdout.split()
    return log[-1] if log else datetime.date.today().isoformat()


def check_entry(e):
    """The details iSekur's /theme picker shows."""
    errs = [f"index.json: {f} is empty" for f in ("author", "description") if not e.get(f)]
    if len(e.get("description", "")) > 140:
        errs.append("index.json: description over 140 characters")
    if "github" in e and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}", e["github"]):
        errs.append("index.json: github is a user name, without @ or a link")
    if len(e.get("contact", "")) > 100:
        errs.append("index.json: contact over 100 characters")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", e.get("added", "")):
        errs.append("index.json: added must be a date, YYYY-MM-DD (python3 check.py --fix fills it)")
    return errs


def load_index():
    with open(os.path.join(HERE, "index.json"), encoding="utf-8") as f:
        return json.load(f)


def main():
    fix = "--fix" in sys.argv
    files = sorted(glob.glob(os.path.join(THEMES, "*.theme")))
    index = load_index()
    by_file = {e["name"]: e for e in index}
    failed = False
    for path in files:
        name = os.path.basename(path)[:-6]
        errs, _ = check_theme(path)
        entry = by_file.get(name)
        if entry is None:
            errs.append("not listed in index.json (add an entry)")
        else:
            if fix and not entry.get("added"):
                entry["added"] = added_on(path)
            errs += check_entry(entry)
            sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
            if entry.get("sha256") != sha:
                if fix:
                    entry["sha256"] = sha
                else:
                    errs.append("index.json: sha256 does not match the file (run python3 check.py --fix)")
        for e in errs:
            print(f"{name}.theme: {e}")
        failed |= bool(errs)
    for e in index:
        if not os.path.exists(os.path.join(THEMES, e["name"] + ".theme")):
            print(f"index.json: {e['name']} has no themes/{e['name']}.theme")
            failed = True
    if fix:
        index.sort(key=lambda e: e["name"])
        with open(os.path.join(HERE, "index.json"), "w", encoding="utf-8") as f:
            json.dump(index, f, indent=2, ensure_ascii=False)
            f.write("\n")
        refresh_readme(index)
        print("index.json and README.md updated")
        return 0 if not failed else 1
    print(f"{len(files)} themes checked" + ("" if not failed else ": errors above"))
    return 1 if failed else 0


def refresh_readme(index):
    path = os.path.join(HERE, "README.md")
    text = open(path, encoding="utf-8").read()
    rows = ["| Theme | Author | What it looks like | Install |", "|---|---|---|---|"]
    for e in index:
        shot = f"![{e['name']}](screenshots/{e['name']}.png)" if os.path.exists(os.path.join(HERE, "screenshots", e["name"] + ".png")) else ""
        rows.append(f"| **{e['name']}** | {e['author']} | {(e['description'] + ' ' + shot).strip()} | [.theme](themes/{e['name']}.theme) |")
    block = "<!-- themes:start -->\n" + "\n".join(rows) + "\n<!-- themes:end -->"
    text = re.sub(r"<!-- themes:start -->.*<!-- themes:end -->", lambda m: block, text, flags=re.S)
    open(path, "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    sys.exit(main())

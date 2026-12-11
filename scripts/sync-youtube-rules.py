#!/usr/bin/env python3
"""Updates Clipper's YouTube rules from uBlock Origin's "Quick fixes" filter list.

YouTube changes which request tokens get videos served without ads every week or so, and
uBlock Origin's maintainers follow it in filters/quick-fixes.txt. This reads the YouTube rules
there (the tokens to try, what each one changes in the player's request, the timers to shorten)
and writes them into the rules file Clipper downloads. Everything else in the file is kept.

Usage: sync-youtube-rules.py RULES_FILE [QUICK_FIXES_FILE]
Exits 0 with "unchanged" or "updated", and 1 when the list no longer has rules it can read,
which means uBlock Origin changed how it does this and the script needs a look.
"""
import datetime
import json
import re
import sys
import urllib.request

QUICK_FIXES = "https://raw.githubusercontent.com/uBlockOrigin/uAssets/master/filters/quick-fixes.txt"

TOKENS = re.compile(r'startsWith\("https://www\.youtube\.com/embed/"\)\?\[([^\]]*)\]:\[([^\]]*)\]')
EDIT = re.compile(
    r'^www\.youtube\.com##\+js\(trusted-edit-inbound-object, JSON\.stringify, 0, '
    r'\[\?\.(\w+)\]\[\?\.context\.client\.userAgent\*="(\w+)"\]'
    r'(?:\.([\w.]+)\[\?\.clientName=="(\w+)"\])?\+=(\{.*\})\)$'
)
TIMER = re.compile(r'^www\.youtube\.com##\+js\(nano-stb, (\[native code\])?, (\d+), ([\d.]+)\)$')
ABNORMALITY = re.compile(r'\.includes\("(\w+)"\)&&\(r\[0\]=function\(\)\{\}\)')


def names(listed):
    return [name.strip().strip('"') for name in listed.replace("\\,", ",").split(",") if name.strip()]


def parse(text):
    active = [line for line in text.splitlines() if line.startswith("www.youtube.com##+js(")]
    reload_script = next((line for line in active if line.startswith("www.youtube.com##+js(rpnt, script,") and TOKENS.search(line)), None)
    if reload_script is None:
        raise SystemExit("No active reload script with tokens in the list")
    embed, watch = TOKENS.search(reload_script).groups()
    tokens = {"watch": names(watch), "embed": names(embed)}

    edits = []
    for line in active:
        match = EDIT.match(line)
        if not match:
            continue
        request_key, token, path, client_name, merge = match.groups()
        merge = json.loads(merge.replace("\\,", ","))
        if not all(isinstance(v, str) for v in merge.values()):
            raise SystemExit(f"Unexpected values in {line}")
        edit = {"token": token, "requestKey": request_key, "path": path or "", "merge": merge}
        if client_name:
            edit["clientName"] = client_name
        edits.append(edit)
    known = set(tokens["watch"]) | set(tokens["embed"])
    edits = [edit for edit in edits if edit["token"] in known]
    if not edits:
        raise SystemExit("No token edits in the list")

    timers = []
    for line in active:
        match = TIMER.match(line)
        if match:
            timers.append({"delay": int(match.group(2)), "factor": float(match.group(3)), "nativeOnly": bool(match.group(1))})
    markers = sorted(set(ABNORMALITY.findall(reload_script)))
    return {"tokens": tokens, "tokenEdits": edits, "timers": timers, "abnormalityMarkers": markers}


def next_version(current):
    today = int(datetime.date.today().strftime("%Y%m%d")) * 100
    return max(today + 1, current + 1)


def main():
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    path = sys.argv[1]
    if len(sys.argv) == 3:
        text = open(sys.argv[2], encoding="utf-8").read()
    else:
        with urllib.request.urlopen(QUICK_FIXES, timeout=30) as response:
            text = response.read().decode("utf-8")
    rules = json.load(open(path, encoding="utf-8"))
    parsed = parse(text)
    if all(rules.get(key) == value for key, value in parsed.items()):
        print("unchanged")
        return
    rules.update(parsed)
    rules["version"] = next_version(rules["version"])
    with open(path, "w", encoding="utf-8") as file:
        json.dump(rules, file, indent=2)
        file.write("\n")
    print("updated")


if __name__ == "__main__":
    main()

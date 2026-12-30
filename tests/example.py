"""Check local documentation links and the two storyboard revisions offline."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
for folder in (root, root / "docs", root / "examples"):
    for doc in folder.glob("*.md" if folder == root else "**/*.md"):
        for href in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
            if href.startswith(("https://", "#")):
                continue
            target = (doc.parent / href.split("#")[0]).resolve()
            assert target.is_relative_to(root) and target.is_file(), (doc, href)


def shots(version):
    path = root / "examples" / "umbrella" / "work" / f"{version}.md"
    rows = re.findall(r"^\| (\d+) \| (\d+)–(\d+) \| (.+) \|$", path.read_text(encoding="utf-8"), re.M)
    assert len(rows) == 6
    cursor = 0
    for number, (shot, start, end, text) in enumerate(rows, 1):
        assert int(shot) == number and int(start) == cursor < int(end)
        cursor = int(end)
    assert cursor == 30
    return rows


a, b = shots("v1"), shots("v2")
assert a[:5] == b[:5] and a[5][:3] == b[5][:3] and a[5][3] != b[5][3]
print("Local links OK. Two 30-second cuts, only shot 6 changed.")

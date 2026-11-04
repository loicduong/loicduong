"""Refresh the marked sections of README.md. The idea comes from simonw/simonw."""
import json
import pathlib
import re
import subprocess

USER = "loicduong"
PLUGIN = "vite-plugin-vue-layouts-next"
README = pathlib.Path(__file__).parent / "README.md"
BRACKETS = {ord("["): "\\[", ord("]"): "\\]"}


def gh(path):
    result = subprocess.run(
        ["gh", "api", path], capture_output=True, encoding="utf-8", check=True
    )
    return json.loads(result.stdout)


def replace_section(content, marker, lines):
    block = f"<!-- {marker} starts -->\n" + "\n\n".join(lines) + f"\n<!-- {marker} ends -->"
    pattern = rf"<!-- {marker} starts -->.*<!-- {marker} ends -->"
    return re.sub(pattern, lambda _: block, content, flags=re.DOTALL)


def releases():
    items = gh(f"repos/{USER}/{PLUGIN}/releases?per_page=5")
    return [
        f"[{PLUGIN} {item['tag_name']}]({item['html_url']}) - {item['published_at'][:10]}"
        for item in items
    ]


def merged_prs():
    query = f"author:{USER}+is:pr+is:merged+-user:{USER}"
    items = gh(f"search/issues?q={query}&sort=updated&per_page=5")["items"]
    lines = []
    for item in items:
        repo = item["repository_url"].split("/repos/")[1]
        title = item["title"].translate(BRACKETS)
        lines.append(f"[{title}]({item['html_url']}) in {repo} - {item['closed_at'][:10]}")
    return lines


if __name__ == "__main__":
    content = README.read_text(encoding="utf-8")
    content = replace_section(content, "releases", releases())
    content = replace_section(content, "prs", merged_prs())
    README.write_text(content, encoding="utf-8", newline="\n")

"""Publish a GitHub release for the newest build in Tegaro's update feed, unless it exists already."""
import html
import re
import subprocess
import sys
import urllib.request

FEED = "https://tegaro.app/appcast.xml"


def newest(feed: str) -> tuple[str, str, str]:
    item = re.search(r"<item>(.*?)</item>", feed, re.S).group(1)
    version = re.search(r"<sparkle:shortVersionString>([\d.]+)<", item).group(1)
    url = re.search(r'url="(https://releases\.klavadabra\.com/[^"]+\.dmg)"', item).group(1)
    notes = re.search(r"<!\[CDATA\[(.*?)\]\]>", item, re.S).group(1)
    notes = re.sub(r"<h2>.*?</h2>", "", notes, flags=re.S)
    notes = re.sub(r"<h3>(.*?)</h3>", r"\n### \1\n", notes)
    notes = re.sub(r"<li>(.*?)</li>", r"- \1", notes, flags=re.S)
    notes = html.unescape(re.sub(r"<[^>]+>", "", notes))
    return version, url, re.sub(r"\n{3,}", "\n\n", notes).strip()


def main() -> None:
    # The site refuses Python's default client name.
    request = urllib.request.Request(FEED, headers={"User-Agent": "tegaro-release-notes"})
    with urllib.request.urlopen(request, timeout=30) as response:
        version, url, notes = newest(response.read().decode())
    if subprocess.run(["gh", "release", "view", f"v{version}"], capture_output=True).returncode == 0:
        print(f"v{version} is already published")
        return
    body = f"[Download Tegaro {version}]({url}) · `brew install --cask nikolai-iakubovskii/tegaro/tegaro`\n\n{notes}\n"
    if "--dry-run" in sys.argv:
        print(body)
        return
    subprocess.run(["gh", "release", "create", f"v{version}", "--title", f"Tegaro {version}", "--notes-file", "-"], input=body, text=True, check=True)


if __name__ == "__main__":
    main()

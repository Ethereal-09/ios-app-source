import json
import os
import re
import sys
import tempfile
from pathlib import Path


BOKI = "https://github.boki.moe/"
GITHUB_FILE = re.compile(
    r"(?<![\w/])https?://(?:raw\.githubusercontent\.com/|objects\.githubusercontent\.com/|"
    r"release-assets\.githubusercontent\.com/|github\.com/[^/\s]+/[^/\s]+/"
    r"(?:releases/download/|raw/|blob/|archive/))",
    re.IGNORECASE,
)


def write_sources(source):
    original = json.dumps(source, ensure_ascii=False, indent=2) + "\n"
    Path("app.json").write_text(original, encoding="utf-8")
    mirror = dict(source, name=source["name"] + "（加速）", identifier=source["identifier"] + ".boki",
                  sourceURL=source["sourceURL"].rsplit("/", 1)[0] + "/app-boki.json")
    content = json.dumps(mirror, ensure_ascii=False, indent=2) + "\n"
    Path("app-boki.json").write_text(GITHUB_FILE.sub(lambda m: BOKI + m[0], content), encoding="utf-8")


def build_source(repo, branch, name, releases):
    apps = {}
    for release in sorted(releases, key=lambda item: item.get("published_at") or "", reverse=True):
        tag = release["tag_name"]
        if release["draft"] or release["prerelease"] or not tag.startswith("ipa/"):
            continue
        meta = json.loads(release["body"])
        bundle = meta["bundleIdentifier"]
        if tag != f"ipa/{bundle}/{meta['version']}/{meta['buildVersion']}":
            raise ValueError(f"Release metadata mismatch for {tag}")
        if bundle in apps:
            continue
        asset, = [asset for asset in release["assets"] if asset["name"] == "app.ipa"]
        entry = {key: meta[key] for key in ("name", "bundleIdentifier", "version", "buildVersion")}
        entry.update(versionDate=release["published_at"], size=asset["size"],
                     downloadURL=asset["browser_download_url"], type=1)
        for field in ("iconURL", "versionDescription"):
            if meta.get(field):
                entry[field] = meta[field]
        icon_name = f"{bundle}.png"
        if Path(icon_name).name == icon_name and (Path("icons") / icon_name).is_file():
            entry["iconURL"] = f"https://raw.githubusercontent.com/{repo}/{branch}/icons/{icon_name}"
        apps[bundle] = entry
    return dict(name=name, identifier="github." + repo.replace("/", "."),
                sourceURL=f"https://raw.githubusercontent.com/{repo}/{branch}/app.json",
                apps=sorted(apps.values(), key=lambda app: app["name"].casefold()))


if __name__ == "__main__":
    releases = [release for page in json.load(sys.stdin) for release in page]
    source = build_source(os.environ["GITHUB_REPOSITORY"], os.environ["SOURCE_BRANCH"],
                          os.environ.get("SOURCE_NAME") or "我的 iOS 软件源", releases)
    from scan_sources import scan

    index = Path("app.json")
    previous = {a["bundleIdentifier"]: a for a in json.loads(index.read_text(encoding="utf-8"))["apps"]} if index.exists() else {}
    for config in json.loads(Path(__file__).with_name("public-apps.json").read_text(encoding="utf-8")):
        old = previous.get(config["bundle"])
        try:
            with tempfile.TemporaryDirectory() as tmp:
                entry = scan(config, [], Path(tmp), previous_entry=old, direct=True)
        except Exception as error:
            if old is None:
                raise
            print(f"::warning::{config['repo']} 扫描失败，沿用上一版：{error}", file=sys.stderr)
            entry = old
        source["apps"].append(entry)
    source["apps"].sort(key=lambda app: app["name"].casefold())
    write_sources(source)

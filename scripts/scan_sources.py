import base64
import fnmatch
import hashlib
import json
import os
import plistlib
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import quote


def gh(token, *args):
    env = {k: v for k, v in os.environ.items() if k not in ("UPSTREAM_READ_TOKEN", "GH_TOKEN")}
    result = subprocess.run(["gh", *args], env={**env, "GH_TOKEN": token},
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        status = re.search(rb"HTTP (\d{3})", result.stderr)
        raise RuntimeError("GitHub 请求失败" + (f" (HTTP {status[1].decode()})" if status else ""))
    return result.stdout


def scan(config, public_releases, folder, previous_entry=None, direct=False):
    write = os.environ["GH_TOKEN"]
    read = write if direct else os.environ["UPSTREAM_READ_TOKEN"]
    dest = os.environ["GITHUB_REPOSITORY"]
    repo, bundle = config["repo"], config["bundle"]
    if not re.fullmatch(r"[A-Za-z0-9.-]+", bundle):
        raise ValueError("Bundle ID 格式错误")
    release = json.loads(gh(read, "api", f"repos/{repo}/releases/latest"))
    assets = [a for a in release["assets"] if a["state"] == "uploaded"
              and fnmatch.fnmatchcase(a["name"], config["asset"])]
    if len(assets) != 1 or not assets[0]["name"].endswith(".ipa"):
        raise ValueError("正式 Release 需有一个符合配置的 IPA")
    asset = assets[0]
    digest = asset.get("digest")
    if not re.fullmatch(r"sha256:[a-f0-9]{64}", digest or ""):
        raise ValueError("IPA 缺少可核对的 SHA-256")
    prefix = f"ipa/{bundle}/"
    matched = next((r for r in public_releases if r["tag_name"].startswith(prefix)
                    and not r["draft"] and not r["prerelease"]
                    and any(a["name"] == "app.ipa" and a.get("digest") == digest for a in r["assets"])), None)
    if direct and previous_entry and previous_entry.get("sha256") == digest.removeprefix("sha256:"):
        meta = {key: previous_entry[key] for key in ("name", "bundleIdentifier", "version", "buildVersion")}
    elif matched:
        meta = json.loads(matched["body"])
        tag = matched["tag_name"]
    else:
        ipa = folder / "app.ipa"
        gh(read, "release", "download", "--repo", repo, "--pattern", asset["name"],
           "--output", str(ipa), "--", release["tag_name"])
        with ipa.open("rb") as f:
            if "sha256:" + hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("IPA 摘要不匹配")
        with zipfile.ZipFile(ipa) as archive:
            info, = [p for p in archive.namelist() if re.fullmatch(r"Payload/[^/]+\.app/Info\.plist", p)]
            app = plistlib.loads(archive.read(info))
        version, build = app["CFBundleShortVersionString"], app["CFBundleVersion"]
        if app["CFBundleIdentifier"] != bundle or not all(re.fullmatch(r"[0-9]+(?:\.[0-9]+)*", x)
                                                           for x in (version, build)):
            raise ValueError("IPA 的 Bundle ID 或版本不符合配置")
        tag = f"{prefix}{version}/{build}"
        if any(r["tag_name"] == tag for r in public_releases):
            raise ValueError("相同版本和构建号已存在，请核对公开附件")
        meta = dict(name=app.get("CFBundleDisplayName") or app["CFBundleName"],
                    bundleIdentifier=bundle, version=version, buildVersion=build)
    notes = (release.get("body") or "").strip()
    meta.pop("versionDescription", None)
    if notes:
        meta["versionDescription"] = notes
    picture = None
    if config.get("icon"):
        icon = json.loads(gh(read, "api", "--method", "GET", "-f", "ref=" + release["tag_name"],
                             f"repos/{repo}/contents/{quote(config['icon'])}"))
        if icon.get("encoding") != "base64":
            icon = json.loads(gh(read, "api", f"repos/{repo}/git/blobs/{icon['sha']}"))
        picture = base64.b64decode(icon["content"])
        if not picture.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("图标不是 PNG")
    notes_file = folder / "metadata.json"
    notes_file.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    if not direct and not matched:
        gh(write, "release", "create", tag, str(ipa), "--repo", dest, "--title",
           f"{meta['name']} {version} ({build})", "--notes-file", str(notes_file))
    elif not direct and meta != json.loads(matched["body"]):
        gh(write, "release", "edit", tag, "--repo", dest, "--notes-file", str(notes_file))
    if picture:
        icon_path = Path("icons") / (bundle + ".png")
        icon_path.parent.mkdir(exist_ok=True)
        if not icon_path.exists() or icon_path.read_bytes() != picture:
            icon_path.write_bytes(picture)
    if direct:
        meta.update(versionDate=release["published_at"], size=asset["size"], type=1,
                    downloadURL=asset["browser_download_url"], sha256=digest.removeprefix("sha256:"))
        if picture:
            meta["iconURL"] = f"https://raw.githubusercontent.com/{dest}/{os.environ['SOURCE_BRANCH']}/icons/{bundle}.png"
        return meta
    print(f"{bundle} {meta['version']} ({meta['buildVersion']})：" +
          ("已收录，跳过 IPA 下载" if matched else "已发布新 IPA"))


if __name__ == "__main__":
    configs = json.loads(os.environ["UPSTREAM_APPS"])
    if not isinstance(configs, list) or not configs:
        raise ValueError("请配置 UPSTREAM_APPS 应用列表")
    pages = json.loads(gh(os.environ["GH_TOKEN"], "api", "--paginate", "--slurp",
                          f"repos/{os.environ['GITHUB_REPOSITORY']}/releases?per_page=100"))
    releases = [r for page in pages for r in page]
    failures = []
    for index, config in enumerate(configs, 1):
        try:
            with tempfile.TemporaryDirectory() as tmp:
                scan(config, releases, Path(tmp))
        except Exception as error:
            print(f"第 {index} 个应用扫描失败（{type(error).__name__}）")
            failures.append(index)
    if failures:
        raise SystemExit(1)

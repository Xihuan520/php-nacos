#!/usr/bin/env python3
"""Collect php-nacos attachments, upstream source archives, and Packagist dist files.

Idempotent and append-only: content-addressed files preserve changed contents;
timestamped manifests and checksums are retained. Existing release assets are
never deleted by this script.
"""
from __future__ import annotations

import hashlib
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(sys.argv[1]).resolve()
UPSTREAM = "bufanyun/php-nacos"
META = ROOT / "mirror"
ATT = META / "attachments"
SOURCE = ROOT / "source"
GIT_SRC = SOURCE / "git-archive"
CODE_SRC = SOURCE / "github-codeload"
PKG_SRC = SOURCE / "packagist"
ARCHIVE = ROOT / "archive"
for p in (ATT, SOURCE, GIT_SRC, CODE_SRC, PKG_SRC, ARCHIVE):
    p.mkdir(parents=True, exist_ok=True)

STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
TEXT_SUFFIX = {".md", ".txt", ".json", ".jsonl", ".php", ".sh", ".yml", ".yaml",
               ".xml", ".sql", ".env", ".example", ".gitignore", ".gitmodules"}
IMAGE_SUFFIX = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".avif", ".bmp",
                ".mp4", ".mov", ".webm", ".m4v"}
URL_RE = re.compile(r"https?://[^\s\"'<>()]+?\.(?:" + "|".join(
    s[1:] for s in IMAGE_SUFFIX) + r")(?:\?[^\s\"'<>()]*)?", re.I)
MD_IMG_RE = re.compile(r"!\[[^\]]*\]\(\s*<?([^)\s>]+)(?:\s+\"[^\"]*\")?\s*\)", re.I)
HTML_IMG_RE = re.compile(
    r"<img\b[^>]*?(?:src|data-src)\s*=\s*[\"']([^\"']+)[\"']", re.I)
AVATAR_HOSTS = {"avatars.githubusercontent.com", "user-images.githubusercontent.com",
                "private-user-images.githubusercontent.com", "githubusercontent.com",
                "camo.githubusercontent.com", "github.com"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_name(url: str, fallback_ext: str = ".bin") -> str:
    p = urlparse(url).path
    name = Path(p).name
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", name)[:100] or "asset"
    ext = Path(p).suffix.lower()
    if ext not in IMAGE_SUFFIX:
        ext = fallback_ext
    return name if name.endswith(ext) else name + ext


def http_get(url: str, dst: Path, timeout: int = 180) -> tuple[int, str, int]:
    req = urllib.request.Request(url, headers={
        "User-Agent": "php-nacos-full-mirror/1.0",
        "Accept": "*/*",
    })
    last: Exception | None = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                ctype = (r.headers.get("Content-Type") or "").split(";")[0].strip()
                data = r.read()
                if not data:
                    raise RuntimeError("empty response")
                tmp = dst.with_name(dst.name + f".tmp-{os.getpid()}-{attempt}")
                tmp.write_bytes(data)
                os.replace(tmp, dst)
                return r.status, ctype, len(data)
        except (urllib.error.URLError, TimeoutError, OSError, RuntimeError) as e:
            last = e
            time.sleep(1 + attempt * 2)
    raise RuntimeError(f"GET failed {url}: {last}")


def ext_from_content_type(ctype: str, url: str) -> str:
    ext = Path(urlparse(url).path).suffix.lower()
    if ext in IMAGE_SUFFIX:
        return ext
    guessed = mimetypes.guess_extension(ctype or "")
    return guessed if guessed in IMAGE_SUFFIX else ".img"


def git_files() -> list[Path]:
    cp = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"],
                        capture_output=True, check=True)
    return [ROOT / p.decode("utf-8", "replace")
            for p in cp.stdout.split(b"\0") if p]


def collect_attachments() -> dict:
    url_sources: dict[str, set[str]] = {}
    local_records: list[dict] = []
    scanned = 0

    def add_url(url: str, source: str) -> None:
        url = url.strip().rstrip(".,;:")
        if not url or url.startswith(("data:", "javascript:", "mailto:")):
            return
        if url.startswith("//"):
            url = "https:" + url
        url_sources.setdefault(url, set()).add(source)

    files = git_files()
    # Generated metadata may contain URLs not present in Git's original tree.
    for p in META.rglob("*"):
        if not p.is_file() or ATT in p.parents:
            continue
        if p.suffix.lower() in TEXT_SUFFIX or p.name in {"manifest.json"}:
            files.append(p)

    for path in files:
        try:
            if not path.is_file() or path.stat().st_size > 30 * 1024 * 1024:
                continue
            raw = path.read_bytes()
            if b"\0" in raw[:4096]:
                continue
            text = raw.decode("utf-8", "ignore")
            scanned += 1
        except OSError:
            continue
        rel = str(path.relative_to(ROOT))
        for rx in (MD_IMG_RE, HTML_IMG_RE, URL_RE):
            for m in rx.finditer(text):
                add_url(m.group(1), rel)

    records = []
    for url, sources in sorted(url_sources.items()):
        parsed = urlparse(url)
        source_list = sorted(sources)
        if parsed.scheme not in ("http", "https"):
            # Local relative paths were resolved separately; anything else is inert.
            continue
        url_hash = hashlib.sha1(url.encode()).hexdigest()[:12]
        ext = Path(parsed.path).suffix.lower()
        if ext not in IMAGE_SUFFIX:
            # Avatar URLs often omit extensions; use a stable placeholder until fetch.
            ext = ".img"
        dst = ATT / f"remote-{url_hash}{ext}"
        rec = {"url": url, "sources": source_list, "kind": "remote",
               "local_path": None, "sha256": None, "size": None,
               "status": None, "content_type": None}
        try:
            if dst.exists() and dst.stat().st_size > 0:
                rec.update(status="cached", size=dst.stat().st_size,
                           sha256=sha256_file(dst),
                           local_path=str(dst.relative_to(ROOT)))
            else:
                status, ctype, size = http_get(url, dst)
                if ctype and ctype.startswith("image/") and dst.suffix == ".img":
                    fixed = dst.with_suffix(ext_from_content_type(ctype, url))
                    if fixed != dst:
                        if fixed.exists():
                            old_hash = sha256_file(fixed)
                            dst.rename(fixed.with_name(
                                fixed.name + f".changed-{old_hash[:10]}"))
                        dst.rename(fixed)
                        dst = fixed
                rec.update(status=status, content_type=ctype, size=size,
                           sha256=sha256_file(dst),
                           local_path=str(dst.relative_to(ROOT)))
        except Exception as e:  # noqa: BLE001 - failure must be recorded, not abort
            rec.update(status=f"error: {str(e)[:240]}")
        records.append(rec)

    # Local images and other media already tracked by Git.
    for path in git_files():
        if path.suffix.lower() not in IMAGE_SUFFIX:
            continue
        try:
            data = path.read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            dst = ATT / "local" / f"{digest[:16]}{path.suffix.lower()}"
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists():
                shutil.copy2(path, dst)
            local_records.append({
                "source_path": str(path.relative_to(ROOT)),
                "local_path": str(dst.relative_to(ROOT)),
                "sha256": digest, "size": len(data), "status": "cached" if dst.exists() else "copied",
            })
        except OSError as e:  # noqa: BLE001
            local_records.append({"source_path": str(path), "status": f"error: {e}"})

    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "upstream": UPSTREAM,
        "scanned_text_files": scanned,
        "remote_urls": len(records),
        "remote_ok": sum(r["status"] in (200, "cached") for r in records),
        "remote_failed": sum(not str(r["status"]).isdigit() and r["status"] != "cached"
                             for r in records),
        "local_media": len(local_records),
        "local_failed": sum(str(r.get("status", "")).startswith("error")
                            for r in local_records),
        "remote": records,
        "local": local_records,
    }
    ts_path = ATT / f"attachment-manifest-{STAMP}.json"
    ts_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (ATT / "attachment-manifest-latest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    summary = [
        "# php-nacos 附件收集报告", "",
        f"- 生成时间（UTC）：{manifest['generated_at']}",
        f"- 扫描文本文件：{scanned}",
        f"- 远端附件 URL：{len(records)}；成功 {manifest['remote_ok']}；失败 {manifest['remote_failed']}",
        f"- 仓库内媒体文件：{len(local_records)}；失败 {manifest['local_failed']}", "",
        "## 远端附件", "",
    ]
    for r in records:
        summary.append(
            f"- `{r.get('status')}` {r['url']} -> `{r.get('local_path')}` "
            f"({r.get('size')} bytes, {r.get('sha256')})")
    if any(not str(r["status"]).isdigit() and r["status"] != "cached" for r in records):
        summary += ["", "## 失败项", ""]
        for r in records:
            if not (str(r["status"]).isdigit() or r["status"] == "cached"):
                summary.append(f"- {r['url']}: {r['status']}")
    (ATT / "ATTACHMENT-SUMMARY.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    return manifest


def git_tags() -> list[str]:
    cp = subprocess.run(
        ["git", "-C", str(ROOT), "for-each-ref", "--format=%(refname:short)", "refs/tags"],
        capture_output=True, text=True, check=True)
    return [x for x in cp.stdout.splitlines() if x]


def collect_sources() -> dict:
    tags = git_tags()
    files: list[dict] = []

    def record(path: Path, kind: str, tag: str, url: str | None = None,
               status: str = "ok") -> None:
        rel_path = str(path.relative_to(SOURCE)) if path.is_relative_to(SOURCE) else str(path)
        if path.exists() and path.is_file():
            files.append({
                "kind": kind, "tag": tag, "path": rel_path,
                "url": url, "size": path.stat().st_size, "sha256": sha256_file(path),
                "status": status,
            })
        else:
            files.append({"kind": kind, "tag": tag, "path": rel_path, "url": url,
                         "size": 0, "sha256": None, "status": status})

    for tag in tags:
        prefix = f"php-nacos-{tag}/"
        git_file = GIT_SRC / f"php-nacos-{tag}.tar.gz"
        if not git_file.exists() or git_file.stat().st_size == 0:
            cp = subprocess.run(
                ["git", "-C", str(ROOT), "archive", "--format=tar.gz",
                 f"--prefix={prefix}", "-o", str(git_file), tag],
                capture_output=True, text=True)
            if cp.returncode != 0:
                record(git_file, "git-archive", tag, status=f"error: {cp.stderr[:200]}")
                continue
        record(git_file, "git-archive", tag)

        for fmt, ext in (("tar.gz", "tar.gz"), ("zip", "zip")):
            url = f"https://codeload.github.com/{UPSTREAM}/{fmt}/refs/tags/{tag}"
            dst = CODE_SRC / f"php-nacos-{tag}.{ext}"
            if dst.exists() and dst.stat().st_size > 0:
                record(dst, "github-codeload", tag, url, "cached")
                continue
            try:
                http_get(url, dst, timeout=300)
                record(dst, "github-codeload", tag, url)
            except Exception as e:  # noqa: BLE001
                record(dst, "github-codeload", tag, url, f"error: {str(e)[:200]}")

    packagist_url = "https://repo.packagist.org/p2/bufanyun/nacos.json"
    pkg_json = SOURCE / "packagist" / "packagist-bufanyun-nacos.json"
    try:
        http_get(packagist_url, pkg_json)
        pkg = json.loads(pkg_json.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        pkg = {"error": str(e)}
        pkg_json.parent.mkdir(parents=True, exist_ok=True)
        pkg_json.write_text(json.dumps(pkg, ensure_ascii=False, indent=2), encoding="utf-8")

    pkg_versions = ((pkg.get("packages") or {}).get("bufanyun/nacos") or [])
    # p2 metadata may use {"packages": {"name": [...]}} or {"package": {...}}.
    if not pkg_versions and isinstance(pkg.get("package"), dict):
        pkg_versions = [pkg["package"]]
    for item in pkg_versions:
        version = item.get("version", "unknown")
        dist = item.get("dist") or {}
        url = dist.get("url")
        if not url:
            continue
        version_dir = PKG_SRC / version
        version_dir.mkdir(parents=True, exist_ok=True)
        filename = dist.get("name") or safe_name(url, ".zip")
        if not Path(filename).suffix:
            filename += ".zip"
        dst = version_dir / filename
        if dst.exists() and dst.stat().st_size > 0:
            record(dst, "packagist-dist", version, url, "cached")
            continue
        try:
            http_get(url, dst, timeout=300)
            record(dst, "packagist-dist", version, url)
        except Exception as e:  # noqa: BLE001
            record(dst, "packagist-dist", version, url, f"error: {str(e)[:200]}")

    # Checksums are written to timestamped and latest files; never remove old ones.
    checksum_lines = []
    for path in sorted(SOURCE.rglob("*")):
        if not path.is_file() or path.name.startswith("SHA256SUMS"):
            continue
        rel = path.relative_to(SOURCE)
        checksum_lines.append(f"{sha256_file(path)}  {rel.as_posix()}")
    cs_latest = SOURCE / "SHA256SUMS.txt"
    cs_stamp = SOURCE / f"SHA256SUMS-{STAMP}.txt"
    cs_latest.write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")
    shutil.copy2(cs_latest, cs_stamp)

    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "upstream": UPSTREAM,
        "tags": tags,
        "tag_count": len(tags),
        "packagist_versions": len(pkg_versions),
        "file_count": len(files),
        "error_count": sum(str(x["status"]).startswith("error") for x in files),
        "total_bytes": sum(x["size"] or 0 for x in files),
        "checksums": str(cs_latest.relative_to(ROOT)),
        "files": files,
    }
    mf = META / "source-manifest.json"

    collection = ARCHIVE / f"php-nacos-source-collection-{STAMP}.tar.gz"
    with tarfile.open(collection, "w:gz") as tf:
        for d in (GIT_SRC, CODE_SRC, PKG_SRC):
            if d.exists():
                tf.add(d, arcname=d.name)
        tf.add(cs_latest, arcname="SHA256SUMS.txt")

    manifest.update({
        "collection": str(collection.relative_to(ROOT)),
        "collection_size": collection.stat().st_size,
        "collection_sha256": sha256_file(collection),
    })
    mf.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.copy2(mf, META / f"source-manifest-{STAMP}.json")
    shutil.copy2(cs_latest, META / "source-SHA256SUMS.txt")
    with tarfile.open(collection, "a:gz") as tf:
        tf.add(mf, arcname="source-manifest.json")

    coll_cs = ARCHIVE / f"php-nacos-source-collection-{STAMP}.sha256"
    coll_cs.write_text(f"{manifest['collection_sha256']}  {collection.name}\n",
                       encoding="utf-8")

    return manifest


def main() -> int:
    mode = sys.argv[2] if len(sys.argv) > 2 else "all"
    if mode in ("attachments", "all"):
        a = collect_attachments()
        print(json.dumps({"attachments": {k: v for k, v in a.items()
                                          if k not in ("remote", "local")}},
                         ensure_ascii=False))
    if mode in ("sources", "all"):
        s = collect_sources()
        print(json.dumps(s, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

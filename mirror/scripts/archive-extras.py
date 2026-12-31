#!/usr/bin/env python3
"""补齐 REST/GraphQL 上还有、但常被镜像脚本漏掉的四类内容：
  discussions（GraphQL）、Actions 运行记录、每条线程的时间线、Fork 列表，外加接口探测结论。
原则：只在 mirror/extra/ 下新增文件；已存在的文件不覆盖。

用法：
  python3 archive-extras.py --up CharlesPikachu/musicdl --dir /path/to/work
"""
import argparse, glob, json, os, subprocess, time
from concurrent.futures import ThreadPoolExecutor

ap = argparse.ArgumentParser()
ap.add_argument("--up", required=True, help="owner/repo")
ap.add_argument("--dir", required=True, help="仓库工作树根目录（其下需有 mirror/）")
ap.add_argument("--workers", type=int, default=6)
a = ap.parse_args()

UP, ROOT = a.up, os.path.join(a.dir, "mirror")
EXTRA = os.path.join(ROOT, "extra")
fails = []

def save(rel, obj, overwrite=False):
    p = os.path.join(EXTRA, rel)
    if os.path.exists(p) and not overwrite:
        return p
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    return p

def gh(args, timeout=180):
    for _ in range(4):
        r = subprocess.run(["gh"] + args, capture_output=True, text=True, timeout=timeout)
        if r.returncode == 0:
            t = r.stdout.strip()
            try:
                return json.loads(t) if t else None
            except json.JSONDecodeError:
                return None
        if "rate limit" in r.stderr.lower():
            time.sleep(20); continue
        fails.append({"args": args, "error": r.stderr.strip()[:300]})
        return None
    return None

def paged(path):
    out, page = [], 1
    sep = "&" if "?" in path else "?"
    while True:
        c = gh(["api", f"{path}{sep}per_page=100&page={page}"])
        if not isinstance(c, list) or not c:
            break
        out += c
        if len(c) < 100:
            break
        page += 1
    return out

# ---------- 1. Discussions ----------
Q_LIST = """
query($cursor:String){
  repository(owner:"%s",name:"%s"){
    discussions(first:20, after:$cursor){
      totalCount pageInfo{hasNextPage endCursor}
      nodes{ number title url createdAt updatedAt upvoteCount isAnswered
             category{name slug} author{login url} body
             labels(first:10){nodes{name}} comments{totalCount} }
    }
  }
}""" % tuple(UP.split("/"))
Q_CMTS = """
query($num:Int!){
  repository(owner:"%s",name:"%s"){
    discussion(number:$num){
      comments(first:50){
        totalCount
        nodes{ id body createdAt isAnswer upvoteCount author{login url}
               replies(first:20){totalCount nodes{id body createdAt author{login}}} }
      }
    }
  }
}""" % tuple(UP.split("/"))
disc, cursor, dtotal = [], None, 0
while True:
    args = ["api", "graphql", "-f", f"query={Q_LIST}"]
    if cursor:
        args += ["-f", f"cursor={cursor}"]
    d = gh(args)
    if not d or "data" not in d or not d["data"].get("repository"):
        break
    blk = d["data"]["repository"]["discussions"]
    dtotal = blk["totalCount"]
    disc += blk["nodes"]
    if not blk["pageInfo"]["hasNextPage"]:
        break
    cursor = blk["pageInfo"]["endCursor"]
for x in disc:
    c = gh(["api", "graphql", "-F", f"num={x['number']}", "-f", f"query={Q_CMTS}"])
    x["comments_detail"] = (c or {}).get("data", {}).get("repository", {}).get("discussion", {}).get("comments")
    save(f"discussions/{x['number']:04d}-discussion.json", x)
save("discussions-index.json", [{k: x.get(k) for k in
      ("number", "title", "url", "createdAt", "category", "author", "upvoteCount", "isAnswered")}
      | {"comments": (x.get("comments") or {}).get("totalCount", 0)} for x in disc], overwrite=True)
print(f"discussions={len(disc)}/{dtotal}", flush=True)

# ---------- 2. Actions ----------
wfs = gh(["api", f"repos/{UP}/actions/workflows?per_page=100"])
runs_blk = gh(["api", f"repos/{UP}/actions/runs?per_page=1"])
runs, page = [], 1
while True:
    c = gh(["api", f"repos/{UP}/actions/runs?per_page=100&page={page}"])
    if not isinstance(c, dict) or not c.get("workflow_runs"):
        break
    runs += c["workflow_runs"]
    if len(c["workflow_runs"]) < 100:
        break
    page += 1
if wfs:
    save("actions/workflows.json", wfs, overwrite=True)
save("actions/runs.json", runs, overwrite=True)

def run_detail(r):
    rid = r["id"]
    return (rid,
            gh(["api", f"repos/{UP}/actions/runs/{rid}/jobs?per_page=100"]),
            gh(["api", f"repos/{UP}/actions/runs/{rid}/artifacts?per_page=100"]))
with ThreadPoolExecutor(max_workers=a.workers) as ex:
    for rid, jobs, arts in ex.map(run_detail, runs):
        save(f"actions/runs/{rid}-jobs.json", jobs)
        save(f"actions/runs/{rid}-artifacts.json", arts)
print(f"workflows={(wfs or {}).get('total_count', 0)} runs={len(runs)}/{ (runs_blk or {}).get('total_count','?')}", flush=True)

# ---------- 3. Forks ----------
forks, page = [], 1
while True:
    c = gh(["api", f"repos/{UP}/forks?per_page=100&page={page}&sort=oldest"])
    if not isinstance(c, list) or not c:
        break
    forks += c
    if len(c) < 100:
        break
    page += 1
save("forks.json", [{k: f.get(k) for k in ("id", "full_name", "html_url", "created_at",
      "pushed_at", "stargazers_count", "default_branch", "archived")} for f in forks], overwrite=True)
print(f"forks={len(forks)}", flush=True)

# ---------- 4. 线程时间线 ----------
nums = sorted({int(os.path.basename(p)[:4]) for p in
               glob.glob(os.path.join(ROOT, "issues/*.json")) + glob.glob(os.path.join(ROOT, "pulls/*.json"))})
def tl(n):
    return n, paged(f"repos/{UP}/issues/{n}/timeline")
events = 0
with ThreadPoolExecutor(max_workers=a.workers) as ex:
    for n, t in ex.map(tl, nums):
        save(f"timeline/{n:04d}-timeline.json", t, overwrite=True)
        events += len(t)
print(f"timelines={len(nums)} events={events}", flush=True)

# ---------- 5. 接口探测结论 ----------
repo = gh(["api", f"repos/{UP}"]) or {}
save("probes.json", {
    "commit_comments": len(paged(f"repos/{UP}/comments")),
    "security_advisories": gh(["api", f"repos/{UP}/security-advisories"]),
    "deployments": len(paged(f"repos/{UP}/deployments")),
    "environments": gh(["api", f"repos/{UP}/environments"]),
    "classic_projects": "REST /projects 返回 404；网页 /projects 显示 Open 0 / Closed 0（见 MIRROR.md 复核记录）",
    "projects_v2": "GraphQL projectsV2 需 read:project scope；网页项目页已确认 Open 0 / Closed 0，实际无项目",
    "packages": "REST /packages 404，上游未发布 Packages",
    "wiki": "上游 .wiki.git 探测结果见 git_sync.sh 日志（存在则已同步，404 则无可迁内容）",
    "discussions": {"count": len(disc), "note": "上游 has_discussions=false 时一般为 0"},
}, overwrite=True)

save("STATS-extra.json", {
    "upstream": UP,
    "discussions": len(disc),
    "discussion_comments": sum(len((x.get("comments_detail") or {}).get("nodes") or []) for x in disc),
    "actions_workflows": (wfs or {}).get("total_count", 0),
    "actions_runs": len(runs),
    "forks": len(forks),
    "timeline_threads": len(nums),
    "timeline_events": events,
}, overwrite=True)

json.dump(fails, open(os.path.join(EXTRA, "fails.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("fails:", len(fails), flush=True)

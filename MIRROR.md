# bufanyun/php-nacos 完整镜像说明

- 生成时间：2027-01-01 01:56:03 +0800（CST）
- 上游：https://github.com/bufanyun/php-nacos
- 目标仓库：https://github.com/Xihuan520/php-nacos
- 镜像提交：`2ada93fb45efb0a2c9e45084687bcc2fa3af89ca`
- 归档 Release：https://github.com/Xihuan520/php-nacos/releases/tag/archive-20270101-015453

## 1. 采集结果

| 项目 | 数量 |
| --- | ---: |
| 分支 | 2 |
| 标签 | 19 |
| Issue | 0 |
| PR | 0 |
| 评论 | 0 |
| PR Review | 0 |
| Review 评论 | 0 |
| 时间线事件 | 0 |
| Release | 1 |
| Release 资产 | 0 |
| Fork | 0 |
| Contributor | 7 |
| Label | 9 |
| Milestone | 0 |
| Commit 评论 | 0 |
| Actions 运行 | 0 |

## 2. 附件与外部链接

- 扫描源码/Wiki/协作 JSON 文件：221 个。
- 提取 URL：673 条；可下载附件候选：1 个。
- 成功或缓存：0 个；失败：1 个。
- 下载附件总大小：0B。
- 所有 URL、分类、来源文件和失败原因见 `mirror/attachments/links.json`、`mirror/attachments/manifest.json` 与 `mirror/attachments/failures.json`。
- 第三方普通网页链接不会被当作仓库附件整体抓取；GitHub 托管图片、Release 资产、仓库文件、Issue/PR 附件和 API 资产会尝试下载。

## 3. Wiki 与其他功能

- Wiki 克隆状态：`absent-or-disabled`。

Wiki 错误摘要：
```text
Cloning into '/home/user/php-nacos-mirror-20270101/wiki-20270101-015453'...
remote: Repository not found.
fatal: repository 'https://github.com/bufanyun/php-nacos.wiki.git/' not found

```
- GitHub Pages：未启用或无权限访问。
- Discussions：上游仓库元数据显示未启用。
- 原始 Git 引用（含可能存在的 `refs/pull/*`）保存在本地 bare 仓库和全量 bundle 中；GitHub 不允许直接推送 `refs/pull/*`，因此若有 PR，会额外映射为 `pr/N` 与 `pr/N-merge` 分支。

## 4. 完整性校验

- Git 引用比对：本地 21 条、远端 21 条；不一致 0 条，仅本地 0 条，仅远端 0 条。
- 校验和：4 个通过，失败 0 个，缺失 0 个。
- Release 资产：本地 5 个、远端 5 个；大小不一致 0 个，缺失 0 个。
- Git bundle：通过。
- 总体验证结果：**通过**。

## 5. 元数据目录

```text
mirror/
├── repository.json, releases.json, labels.json, ...
├── issues/、pulls/、comments/、reviews/、timeline/
├── attachments/（links/manifest/failures/files）
├── actions-runs.json、actions-workflows.json
├── wiki/（若 Wiki 已初始化）
├── STATS.json、collection-errors.json、remote-refs.txt
└── VERIFY.json（上传后的远端校验）
```

## 6. 复跑与恢复

```bash
bash scripts/extend_full_mirror.sh
sha256sum -c SHA256SUMS.txt
git bundle verify php-nacos-all-refs-*.bundle
```

## 7. 说明

本归档仅用于开源项目备份、审计和离线恢复；源代码、许可证和版权归原作者所有。脚本不执行 `git push --force`、`git push --mirror`、`git prune`、Release 资产删除或旧文件清理。若上游内容已被删除、附件签名过期或 Actions 日志超过保留期，会保留 HTTP 状态与错误信息，不伪造文件。

## 8. 父仓库补充归档（后续补齐）

`bufanyun/php-nacos` 是 `neatlife/php-nacos` 的 fork，且 fork 自身 Issue/PR 为 0。后续已补齐原始父仓库的 18 个 Issue、13 个 PR、评论/评审/附件、时间线、Fork、Actions 元数据、16 个 PR 引用分支、父仓库 bundle、标签源码包和 Composer 分发包。

详细清单、特殊情况和新增 Release 资产见：

- [`mirror/PARENT-ADDENDUM-20270101.md`](mirror/PARENT-ADDENDUM-20270101.md)
- [`mirror/upstream-parent/MIRROR.md`](mirror/upstream-parent/MIRROR.md)
- 归档 Release：<https://github.com/Xihuan520/php-nacos/releases/tag/archive-20270101-015453>

# php-nacos 父仓库、PR 引用与补充附件归档

生成时间：2027-01-01（UTC 2026-12-31 晚间）。

## 1. 仓库关系

`bufanyun/php-nacos` 是 `neatlife/php-nacos` 的 fork，且 fork 的 Issues 功能关闭。仅归档 fork 自身会遗漏原始仓库中的 18 个 Issue、13 个 PR 与相关附件，因此本次额外归档了原始父仓库。

- Fork：<https://github.com/bufanyun/php-nacos>
- 镜像：<https://github.com/Xihuan520/php-nacos>
- 原始父仓库：<https://github.com/neatlife/php-nacos>
- 原始父仓库元数据目录：`mirror/upstream-parent/`

## 2. Git 引用

### Fork（bufanyun/php-nacos）

- 分支：2 个（`master`、`nacos-2.0`）
- 标签：19 个
- 分支/标签 SHA 与目标仓库远端逐一一致；完整校验见：
  - `metadata/git/reference-verification.json`
  - `metadata/git/REFERENCE-VERIFICATION.md`
- 完整 Git bundle：`php-nacos-all-refs-20270101-015453.bundle`

### 原始父仓库（neatlife/php-nacos）

- 分支：2 个（`master`、`nacos-2.0`）
- 标签：18 个；与 fork 同名标签的 SHA 全部一致。
- GitHub 原始 `refs/pull/*` 引用：16 个。
- 已映射为目标仓库中的新增分支：
  - `parent-pr/<PR 编号>`：PR head
  - `parent-pr/<PR 编号>-merge`：PR merge 引用
- 父仓库完整 bundle：`neatlife-php-nacos-all-refs-20261231T175751Z.bundle`
- 父仓库全部标签源码包：`neatlife-php-nacos-tag-archives-20261231T175802Z.tar.gz`

父仓库 `master` 是 fork `master` 的祖先；fork 新增的 `v2.0.1` 至 `v2.0.5` 等提交仍保留在目标仓库 `master` 与 `nacos-2.0` 中。未对已有分支或标签执行强制推送、删除或历史改写。

## 3. 父仓库协作记录与附件

`mirror/upstream-parent/` 包含：

- 18 个 Issue、13 个 PR，共 31 个线程。
- 每个线程的正文、评论；PR 额外包含评审、评审评论、改动文件和提交记录。
- Issue/PR 总索引：`INDEX.md` 与 `MIRROR.md`。
- 附件清单与下载文件：`attachments/`。
- 时间线事件、Fork 列表、Actions、Discussions 等补充数据：`extra/`。

附件结果：

- 远端图片/头像候选 7 个，成功 7 个。
- 仓库内媒体文件 2 个，已按内容哈希复制保留。
- 其中包含 Issue 中的 2 张实际截图：
  - `remote-6ef1dd2304cb.png`
  - `remote-4163c22957a5.png`

Actions 补充结果：

- 工作流：1 个；运行记录：9 次。
- 每个运行的 Jobs、Artifacts 元数据已保存。
- 9 份运行日志均返回 GitHub `HTTP 410`（日志保留期已过或不可用），失败状态记录在：
  `extra/actions/download-manifest.json`。
- 未发现可下载的 Actions Artifacts。

其他统计：

- Discussions：0。
- Fork：47。
- 时间线事件：66。
- 父仓库 Wiki：GitHub 仓库标记为启用，但 `.wiki.git` 初始化克隆返回不存在；因此没有可迁移的 Wiki 页面。

## 4. 源码、Composer 与 Release 附件

Fork 唯一 GitHub Release 为 `v2.0.5`，上游未上传 Release 二进制资产；已将该标签的 Git 源码归档上传到对应 Release。

补充离线源码包包含：

- 19 个标签的 `git archive` 源码包。
- 19 个标签的 GitHub Codeload `tar.gz` 与 `zip` 包。
- Packagist `bufanyun/nacos` 的 18 个可用 dist ZIP。
- 全部文件 SHA256 清单与来源元数据。

文件：

- `php-nacos-source-collection-20261231T175121Z.tar.gz`
- `php-nacos-source-collection-20261231T175121Z.sha256`
- `source-manifest.json`

特殊情况：

1. Packagist 有 19 个版本元数据，但 `v0.0.11` 没有 dist URL；Git 标签源码与 Codeload 源码仍已完整保存。
2. `v2.0.3` 的 Packagist dist 引用为 `b186b290dff0f20e85ef9ca66fa1810e3a19e36f`，而当前 Git 标签 `v2.0.3` 指向 `01f4d384789b849c255ac7c9988e8a9533c4a984`。当前标签归档与历史 Packagist ZIP 均保留，差异在 `metadata/git/REFERENCE-VERIFICATION.md` 中说明。

## 5. 已上传的归档 Release

主归档 Release：

<https://github.com/Xihuan520/php-nacos/releases/tag/archive-20270101-015453>

本次追加的文件：

- `php-nacos-upstream-parent-metadata-20261231T175926Z.tar.gz`
- `neatlife-php-nacos-all-refs-20261231T175751Z.bundle`
- `neatlife-php-nacos-tag-archives-20261231T175802Z.tar.gz`
- `php-nacos-attachments-20261231T175447Z.tar.gz`
- `php-nacos-source-collection-20261231T175121Z.tar.gz`
- `SHA256SUMS-additional-20261231T175926Z.txt`
- 对应的 `.sha256` 校验文件。

原有 Release 资产未删除、未覆盖；同名文件均使用带时间戳的新文件名。

## 6. 保留的限制

- GitHub Actions 原始日志因 `HTTP 410` 无法取得，属于上游保留期限制；运行元数据、Jobs 和 Artifacts 信息仍已归档。
- 父仓库未初始化 Wiki，因此没有 Wiki 页面可迁移。
- `v0.0.11` 无 Packagist dist 包；对应 Git/Codeload 源码不受影响。
- 本次没有执行强制推送、历史改写、分支删除、Release 资产删除或本地目录删除。

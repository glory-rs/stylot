# Stylot 上游核对与迁移记录

核对日期为 2026-12-30。下表是修改前的远端快照。保留 Servo 的 0.26 系列作为开发基线，Glory 和 Apace 继续使用已发布的 Stylo 0.23.0，待消费端适配后一起切换。

| 仓库与分支 | 提交 | 说明 |
| --- | --- | --- |
| [glory-rs/stylot main](https://github.com/glory-rs/stylot/commit/af11cdb514b6dd99fdcb015298853944c9b422d9) | `af11cdb51` | 与 Servo main 完全相同 |
| [servo/stylo main](https://github.com/servo/stylo/commit/af11cdb514b6dd99fdcb015298853944c9b422d9) | `af11cdb51` | 与 Servo 2026-12-01 分支同头，包含 #585 |
| [nicoburns/stylo main](https://github.com/nicoburns/stylo/commit/a05fadffd43bc173b2d6e1e2caf44a36b45354af) | `a05fadffd` | 10 月 19 日，#495 |
| [glory-rs/stylo main](https://github.com/glory-rs/stylo/commit/a05fadffd43bc173b2d6e1e2caf44a36b45354af) | `a05fadffd` | 与 Nico main 完全相同 |
| [glory-rs/stylo glory-release](https://github.com/glory-rs/stylo/commit/ec62d42fcaa124ad927ab974aade120d82ce50a2) | `ec62d42fc` | 旧仓库默认分支，在 main 后增加 7 个提交 |

## glory-release 的七个提交

前五项直接出现在 Servo 的 `2026-10-01` 分支上。第六项由 Servo 以另一个提交号合入。11 月 11 日这六项又随 Mozilla Bug 2091347 进入当前 main 的祖先链。

| 旧提交 | 功能 | Servo 记录 | 当前 main 中的对应提交 |
| --- | --- | --- | --- |
| `633f43ad8` | 元素记录可能存在动画 | [#496](https://github.com/servo/stylo/pull/496) | `888626276` |
| `bd4e31763` | WASM 构建及 CI | [#498](https://github.com/servo/stylo/pull/498) | `278e0277f`， CI 由 Servo 维护 |
| `da29a2a5c` | `interactivity` 和仅限 UA 的 `-moz-inert` | [#497](https://github.com/servo/stylo/pull/497) | `e6f29fc42` |
| `de0f23c54` | `MediaData` 及读写接口 | [#412](https://github.com/servo/stylo/pull/412) | `79313c887`，后续新增媒体偏好字段 |
| `cd230184a` | `background-clip: text` 开关 | [#501](https://github.com/servo/stylo/pull/501) | `ebff78592` |
| `78734bf55` | `-webkit-text-fill-color` 开关 | [#504](https://github.com/servo/stylo/pull/504)，`890aa121c` | `d9438479a` |
| `ec62d42fc` | 11 个包改名、发布工作流、脚本和文档 | 旧仓库特有 | 17 个文件，无 Rust 引擎改动 |

`78734bf55` 和 `890aa121c` 的 Git 树均为 `4e0e02fd7c4e3f288fd005d2e124c0941fea6a5e`。Glory 当前锁定的 [0.23.0 源码](https://github.com/servo/stylo/commit/2dca34592ced37c6aa01733e94206a767194cf9d) 与这棵树仅相差 5 个 Cargo 清单。回退到旧 fork 或再次移植六项功能都会增加维护成本。

## 如何比较重建过的历史

Servo 定期从 Mozilla 过滤分支重新建立下游历史。旧发布分支和当前 main 的共同祖先是 `f563b6d2b`。两侧各有 28 和 196 个可达的独有提交，其中包含重放和合并后的等价修改。应先对照当月分支和文件树，再检查新版实际行为。

| 版本 | 版本提交 | 日期 |
| --- | --- | --- |
| 0.23.0 | `2dca34592` | 11 月 1 日 |
| 0.24.0 | `32359dc3f` | 11 月 10 日 |
| 0.25.0 | `aa6c7fb36` | 11 月 30 日 |
| 0.26.0 | `f8f9c1769` | 12 月 14 日 |

当前 main 在 12 月 1 日的 Mozilla 树 `78161262e` 上叠加 Servo 修改，包含 0.26.0 版本提交之后的变更。0.23.0 至 `af11cdb51` 有 152 个文件不同。版本号相同也需要核对实际 SHA。

在有完整历史的仓库中可用以下命令复查。旧的浅检出可能只显示发布提交。

```sh
git log --reverse --oneline a05fadffd..ec62d42fc
git cherry -v 7f0189de1 ec62d42fc
git rev-parse '78734bf55^{tree}' '890aa121c^{tree}'
git diff --stat 78734bf55 2dca34592
git diff --stat 78734bf55 ec62d42fc
git rev-list --left-right --count ec62d42fc...af11cdb51
git log --oneline af11cdb51 --grep='Bug 2091347'
```

## 额外补丁的取舍

Nico 相比旧 Glory 仓库多出五个分支。三个动画分支的目标已由 [#532](https://github.com/servo/stylo/pull/532) 实现。当前 `crates/stylot/matching.rs` 保留已结束且填充模式为 `forwards` 或 `both` 的动画。采用 [Rec.2020 修正](https://github.com/nicoburns/stylo/commit/fd2b4343191e4ac71e04f73544f97c8da284f546)，依据 [CSS Color 4](https://drafts.csswg.org/css-color-4/#color-conversion-code) 验证带符号的 2.4 次幂、负值和超范围值。

暂缓 `b34aeef4a` 的批量兄弟节点失效处理。它新增公开枚举值 `InsertOrRemoveInBatch`，需要 DOM 调用者显式选择。当前 Apace 没有调用该入口。接入时需测试同时移除多个匹配兄弟节点后 `:has()` 的失效，以及单个插入、追加和移除路径。

两个旧仓库共有的 `fix-rand-wasm` 与 `bd4e31763` 具有相同源码树。`note-may-have-animations` 的实现以 #496 的合入版本为准。`style-more-rebased` 在 `633f43ad8` 上另有 8 项文字排版实验，涉及 ruby、标点、文字适配和垂直对齐，没有进入 `glory-release`。暂缓整组合入，特别是以下两点。

- `eb6f1a7ed` 将 `-webkit-line-clamp` 接到普通行截断开关。Glory 的 HTML 输出使用该前缀，但 Apace 开发提交 `b8844a445` 的布局逻辑排除了 `webkit_legacy`。仅启用解析会让引擎接受原生布局暂时无法执行的声明。应配合竖向 WebKit 盒布局和混合声明顺序一起验证。
- `69d960c9d` 改变了 `vertical-align` 与两项基线属性的关系。Apace 的 `stylo_to_parley.rs` 依赖拆分后的计算值，暂保留 Servo 现有接口。

[Servo upstream](https://github.com/servo/stylo/commit/00e3e58436f3058f37a5e77ad399bac718dbf912) 比 12 月基树多 68 个 Mozilla 提交。保留 Servo 集成层，选取以下四项独立修复，提交消息均记录原 SHA。

| 提交 | 修复 | 验证范围 |
| --- | --- | --- |
| `dc86d6673` | 对数学函数整体取负，保留舍入参数 | 检查 `round(up, 3, 2)` 取负和化简 |
| `a569ec40c` | 等待百分比基数确定后再化简 `abs()` | 负基数回归测试 |
| `7c61ac106` | 深拷贝嵌套声明块并使用目标锁 | 检查地址独立和新锁读取 |
| `00e3e5843` | 重复读取隐藏子树样式时，沿 `display:contents` 祖先链查询缓存 | 编译和工作区测试，仍需带缓存的 DOM 集成测试 |

## 发布和消费端迁移

工作区使用 resolver 3、Rust 2024 和最低 Rust 1.100。六个包均在 `crates/` 下。主包为 `stylot`，其余包使用 `stylot-` 前缀，目录名省略此前缀。Rust 导入名将中划线替换为下划线。保留 Servo 的分包版本和单引擎 `links` 约束，内部依赖固定到精确版本。旧发布脚本绑定旧仓库、旧前缀和已经停用的缓存路径，因此只移植本地归档检查。没有配置自动上传。

使用 crates.io 的 `selectors`、`stylo_traits`、`stylo_derive`、`to_shmem` 和 `to_shmem_derive`。为与 `stylo_traits` 共用类型和 trait 实现，`stylot-atoms`、`stylot-malloc-size-of` 和 `stylot-servo-arc` 分别导出上游 `stylo_atoms`、`stylo_malloc_size_of` 和 `servo_arc`。Apace 的 `style_config` 依赖指向 `stylot-static-refs`。

在 [Apace 0.6.1](https://github.com/glory-rs/apace/commit/28238e3675f7198c0b2c0f7f7ffbce1fea421f23) 的隔离副本中将六个直接依赖指向本地 Stylot。分阶段试编译 `apace-dom` 和 `apace-paint`，为看到后续错误临时跳过了部分实现。以下是已确认的迁移点，尚未完成消费端验收。

| 位置 | 改动及验证重点 |
| --- | --- |
| Apace 工作区 | 保留 `style`、`style_traits`、`style_atoms`、`style_config` 和 `style_dom` 别名，直接使用与 Stylot 相同的注册表版 `selectors` 和 `stylo_traits` |
| DOM 偏好和设备 | `text-underline-offset` 已默认可用，改设 `layout.css.text-underline-position.enabled`。为 `Device::new` 提供提交按钮文案、文档随机键和三项新媒体偏好 |
| DOM 选择器与快照 | 改用 `SnapshotFlags`，处理 `MozTableBorderNonzero` 和 `MozTopmostModal`，核对属性与伪类失效 |
| 旧 HTML 属性样式 | `ApplicableDeclarationBlock<'a>` 借用声明块。需要由元素或文档持有其存储并在属性变化时失效。移除旧 `RuleTree::maybe_gc` 调用 |
| Takia 和 Parley 适配 | 处理 `InternalRuby`、新增的内部显示类型和基线枚举，验证表格、行内布局和垂直对齐 |
| 绘制 | 对 `BackgroundClip::BorderAreaText` 明确绘制语义，覆盖文本裁剪和透明填充组合 |
| Glory | 使用适配后的 Apace 版本并同步更换直接 `style` 依赖，更新 `docs/engine-forks.json`、归档校验和与单一类型身份检查。独立的 Wry 选择器依赖需单独识别 |

发布前用 `python scripts/check_packages.py` 从干净提交生成并编译归档，核对版本、内部依赖、Rust 库名和 Git 来源。实际发布还需确认包名与所有权，并用注册表依赖运行消费端验证。

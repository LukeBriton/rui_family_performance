# RUI - Large Family Performance

[English](README.en.md)

这是面向《十字军之王 III》[RUI:Character Unofficial](https://steamcommunity.com/sharedfiles/filedetails/?id=3239002020) 的本地界面补丁。它限制亲属列表一次接收的人数，尝试减轻大家庭角色打开窗口、切换标签和窗口保持打开时拖动地图的卡顿。开发基于 CK3 1.21.2 和 RUI 20.0。未针对原版角色窗口制作。

## 启用与使用

**仓库已包含基于 RUI:Character Unofficial 20.0（创意工坊 3239002020）生成的四个界面覆盖文件。** 使用这个版本的 RUI 时，克隆后即可安装，无需运行 Python。仍需安装并启用 RUI。

首次手动安装时，把仓库文件夹命名为 `rui_family_performance`，放入文档目录下的 `Paradox Interactive/Crusader Kings III/mod/`。将其中的 `descriptor.mod` 复制到该文件夹的上一级，命名为 `rui_family_performance.mod`，在副本末尾另起一行写入 `path="mod/rui_family_performance"`。已通过脚本安装的玩家可跳过这一步。

在启动器里把 **RUI - Large Family Performance** 加入播放集，排在 **RUI:Character Unofficial** 下方，重新启动游戏。

| 位置 | 默认预览 |
| --- | --- |
| 政治页 | 子女、兄弟姐妹各 3 人 |
| 家庭页 | 子女、兄弟姐妹各 6 人，次配偶、妾室各 4 人 |
| 角色窗口侧栏 | 次配偶 3 人，点额外人数按钮打开名单 |

- **只看人数**　家庭页顶部、放大按钮左侧的小图标可以同时关闭或恢复上述预览。设置在当前游戏会话中跨角色沿用。父母、祖父母、主要配偶等固定头像保留。
- **查看完整名单**　标题保留总数，省略号表示预览受限。点击标题，名单超过 24 人时可以选前 24 人、后 24 人或全部。区间沿用 RUI 的顺序，关闭展开列表后恢复默认。超过 48 人时需选“全部”查看中段，可能再次卡顿。
- **筛选**　先截取区间，再应用 RUI 的筛选。查找所有匹配者时选“全部”。隐藏死者时预览可能为空，仍可点击标题。只要有子女或兄弟姐妹，预览开启时就会提供隐藏死者按钮，省去为显示按钮而扫描亲属的检查。

## 屏幕外的头像也会渲染吗？

RUI 20.0 将完整名单绑定到滚动区域内的列表。侧栏的 `maxverticalslots = 3` 限制纵向排布，数据源仍为 `CharacterWindow.GetSecondarySpouses`。屏幕上看得见的头像数无法说明有多少列表项参与创建、数据更新或布局，也无法证明 GPU 每帧都绘制屏幕外的头像。可参阅 [CK3 界面文档的控件说明](https://github.com/jesec/ck3-modding-wiki/blob/master/wiki_pages/Interface.md#ui-components)。

补丁用 `DataModelFirst` 和 `DataModelSkipFirst` 在绑定时限制条目数。未选中的亲属展开列表及其闲置的详细或简洁模式收到零行。例如，角色有 1,000 名子女时，政治页子女预览最多收到 3 行。这是绑定的条目数，实际耗时仍需实测。游戏仍可能计算完整亲属关系和总数。补丁没有更改人物数据、亲属规则、存档或地图渲染器。

## 更新 RUI 后重新构建

需要 Python 3.10 或更新版本，只使用标准库。在仓库目录运行 PowerShell。默认读取同级的 `3239002020` 文件夹。如果 RUI 在其他位置，设置 `$rui` 为其实际路径。

```powershell
$rui = '..\3239002020'
python build.py --rui $rui
python build.py --rui $rui --check
$env:RUI_PATH = $rui
python -m unittest -v
```

生成器更新下列四个文件，并将本机 RUI 的 `descriptor.mod` 中的版本号写入每个文件的开头。Git 同时跟踪补丁源码和生成文件。`--check` 只核对文件。首次安装也可在构建命令后追加 `--install "CK3 的 mod 目录路径"`，生成指向仓库的 `rui_family_performance.mod`，播放集保持不变。

- `gui/00_tabs/sections/RUI_Ch_family_section.gui`
- `gui/00_tabs/RUI_Ch_family_tab.gui`
- `gui/00_sub_windows/RUI_Ch_social_relationship_sub_window.gui`
- `gui/00_expanded/RUI_Ch_expanded.gui`

其他模组覆盖上述文件时需要合并改动。RUI 更新后重新构建。如果定位界面片段失败，请停用补丁，以免继续加载旧文件。停用只需在播放集中取消勾选。原始 RUI 文件保持不变。

## 如何验证效果

1. 暂停同一存档，固定地图位置、缩放和界面比例。选一位亲属很多的角色，再选一位亲属较少的角色作对照。
2. 比较仅启用 RUI、同时启用补丁、同时启用补丁并关闭预览三种情况。保持其他模组和标签锁定状态一致。
3. 分别记录首次打开耗时、重复打开和切换政治／家庭／关系页的耗时，以及打开窗口后沿同一路线拖动地图时的帧时间。重复几次，分开比较首次与后续结果。
4. 检查区间切换、筛选和点选头像。若没有出现预览开关，检查加载顺序和游戏文档目录的 `logs/error.log`，搜索 `rfp_`、`RFP_` 和上面的文件名。

RUI 20.0 对应的补丁已获玩家实测可用反馈，暂无帧时间或提速比例。离线测试使用模拟名单检查生成的绑定表达式、界面括号和中英文文本键。

感谢 [原版 RUI 作者 @アステリオス](https://steamcommunity.com/sharedfiles/filedetails/?id=2838140104) 和 RUI:Character Unofficial 维护者。随附的四个界面文件改编自 RUI:Character Unofficial 20.0，图标仍由玩家安装的 RUI 提供。

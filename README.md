# 交互式 PRD 与大白板交付

`role-prototype-delivery` 是一个 Codex 技能，用于把产品需求、业务规则和实际页面组织成可操作的评审入口。评审者可以从大白板看清整体和跨角色接续，沿岗位流程走到任务结果，也可以从功能说明或白板直接打开某个页面。

适用于需求确认、设计评审和客户演示。已有可操作页面可以直接接入。

## 两个技能如何配合

- [role-prototype-delivery](SKILL.md) 负责组织交互式 PRD、大白板、角色动线和逐页说明，可独立使用。
- [product-manager-architect](skills/product-manager-architect/SKILL.md) 是可选的配套技能。产品范围、角色任务或业务规则还需要补齐时，可先用它完善产品定义，再沿用同一份定义制作可走查的原型。

## 安装

克隆仓库后，把要用的技能放进 Codex 的个人技能目录。以下命令安装两个技能，已有的同名目录会跳过。只安装主技能时，执行到第一个 `fi` 即可。

```sh
git clone https://github.com/zhongky1995/role-prototype-delivery.git
cd role-prototype-delivery

skills_dir="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills_dir"

if [ ! -e "$skills_dir/role-prototype-delivery" ] && mkdir "$skills_dir/role-prototype-delivery"; then
  cp -R SKILL.md agents references scripts LICENSE "$skills_dir/role-prototype-delivery/"
fi

if [ ! -e "$skills_dir/product-manager-architect" ] && mkdir "$skills_dir/product-manager-architect"; then
  cp -R skills/product-manager-architect/. "$skills_dir/product-manager-architect/"
  cp LICENSE "$skills_dir/product-manager-architect/"
fi
```

重新打开 Codex 后，可以这样使用。

> 使用 $role-prototype-delivery，基于当前项目的需求与已有页面，做一份可走查的交互式 PRD。让评审者能从大白板定位页面，也能按角色完成主要任务。

> 先用 $product-manager-architect 补齐角色任务和关键业务规则，再用 $role-prototype-delivery 把同一份定义做成大白板和角色走查。

## 配套参考与脚本

- [交互原型参考](references/) 包含白板组织、入口与状态、多端协作、演示发布和清单格式。
- [产品设计参考](skills/product-manager-architect/references/) 包含产品构思、业务规则、体验地图和交互式 PRD 的衔接方法。
- [prototype_manifest.py](scripts/prototype_manifest.py) 初始化或检查角色、页面、任务路径和说明的 JSON 清单，仅依赖 Python 3 标准库。命令和示例见[清单使用说明](references/manifest-tools.md)。

## 仓库检查

向 `main` 提交代码或发起合并请求时，GitHub Actions 会检查技能元数据、调用名称、仓库内的链接和常见敏感信息。同时核对两个技能的相互引用，用清单工具检查文档示例，并确认空清单和无效页面引用会被拒绝。检查结果仅覆盖仓库内容，实际使用体验仍需在界面中验证。

本地复现时，在装有 PyYAML 的 Python 环境中，从仓库根目录运行 `python .github/check_skills.py`。检查读取 Git 已跟踪的文件。技能本身无需安装 PyYAML。

## 许可证

本仓库的两个技能均采用 [MIT 许可证](LICENSE)。

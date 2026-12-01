# 交互式 PRD 与大白板交付

`role-prototype-delivery` 是一个 Codex 技能，用于把产品需求、业务规则和实际页面组织成可操作的评审入口。评审者可以从大白板看清整体和跨角色接续，沿岗位流程走到任务结果，也可以从功能说明或白板直接打开某个页面。

适用于需求确认、设计评审和客户演示。已有可操作页面可以直接接入；如果本轮只需静态总览或局部修改，沿用现有交付即可。

## 安装

将仓库克隆到 Codex 的个人技能目录。

```sh
mkdir -p ~/.codex/skills
git clone https://github.com/zhongky1995/role-prototype-delivery.git ~/.codex/skills/role-prototype-delivery
```

如果目标目录中已有这个技能，先保留本地版本，再按需更新。重新打开 Codex 后，在对话中使用：

> 使用 $role-prototype-delivery，基于当前项目的需求与已有页面，做一份可走查的交互式 PRD。让评审者能从大白板定位页面，也能按角色完成主要任务，并在每个详细页看到“本页说明”。

## 仓库内容

- [SKILL.md](SKILL.md) 描述交付结构、实施步骤和走查范围。
- [references/](references/) 包含白板组织、入口与状态、多端协作、演示发布和清单格式的参考。
- [prototype_manifest.py](scripts/prototype_manifest.py) 初始化或检查角色、页面、任务路径和说明的 JSON 清单，仅依赖 Python 3 标准库。命令和示例见[清单使用说明](references/manifest-tools.md)。

## 许可证

本仓库采用 [MIT 许可证](LICENSE)。

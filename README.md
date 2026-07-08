> AI 请读 `AGENTS.md`。

# work_assistant_ws — 通用数据处理工作空间

遵循：**先沟通 → 一步一做 → 验证 → 确认 → 归档**。

## 现有项目

| 项目 | 状态 | 说明 |
|------|------|------|
| `001_欠货统计_backlog_stats` | ✅ 已完成 | 钣金件订单交付数据清洗（去重+合并+审计） |
| `002_next_template` | ⏳ 待启用 | 下一个项目模板 |

每个项目文件夹内有自己的 `README.md` 文档，包含操作指南和数据质量报告。

## 新建项目

```bash
mkdir projects/<新项目名>
cp _templates/* projects/<新项目名>/
```

将源数据放入 `projects/<新项目名>/_source_readonly/`，然后与 AI 沟通逐步完成。

## 工作方式

所有数据操作通过 Python 脚本在 `_stage/` 中完成，源文件只读不写，每步归档可回滚。

# AGENTS.md — <项目名>

> **方式**：通过 LLM + Python 脚本逐步操作：**沟通 → 一步 → 验证 → 确认 → 归档**，不跳步。

## 核心规则

| 规则 | 说明 |
|------|------|
| 源文件只读 | 脚本只从 `_source_readonly/` 读取，绝不写入 |
| 在 `_stage/` 操作 | 复制后操作，不动源文件 |
| 每步归档 | 完成后快照到 `_stage/archive/` |
| 编码 | `utf-8-sig`（BOM） |
| CSV 解析 | `csv.reader`，勿用 `readlines`/`split` |
| 复制 | `shutil.copyfile()`（`copy()`/`copy2()` 会保留只读权限，禁止使用） |
| 虚拟环境 | 建议在 `.venv/` 中运行（纯标准库可不安装） |
| 仅用脚本 | 增删改查通过 Python，AI 不直接改文件 |

## 工作流

```
沟通方案 → 执行一步 → 立即验证 → 用户确认 → 归档 → （返回第一步）
```

## 数据结构

（填写说明）

## 操作步骤

（根据需求编写）

## 目录结构

```
_source_readonly/        只读源文件
_stage/
├── <step_01>/           第一步
├── <step_02>/           第二步
└── archive/             归档
scripts/                 脚本
AGENTS.md + README.md + CHANGELOG.md
```

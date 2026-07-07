# work_assistant_ws — 通用数据处理工作空间

> 本空间管理多个数据项目，每个在 `projects/<项目名>/` 下独立运行。

---

## 工作方式

```
先沟通方案 → 执行一步 → 验证结果 → 用户确认 → 归档存档 → 进入下一步
```

## 核心规则

| # | 规则 | 说明 |
|---|------|------|
| # | 规则 | 说明 |
|---|------|------|
| 1 | **源文件只读** | 脚本只从 `_source_readonly/` 读取，绝不写入 |
| 2 | **在 `_stage/` 操作** | 复制文件到 `_stage/<步骤名>/` 后操作，不动源文件 |
| 3 | **每步归档** | 完成后快照到 `_stage/archive/<步骤名>_<ts>/` |
| 4 | **用 `shutil.copyfile()`** | `copy()`/`copy2()` 会保留只读权限，禁止使用 |
| 5 | **utf-8-sig** | 全部 CSV 带 BOM，兼容 Excel |
| 6 | **`csv.reader`** | 勿用 `readlines()`/`split()`——嵌入换行导致错位 |
| 7 | **虚拟环境** | 操作在 `.venv/` 中执行（项目纯标准库时可选） |
| 8 | **仅用脚本** | 所有数据操作通过 Python，AI 不直接改文件 |

## 目录结构

```
work_assistant_ws/
├── AGENTS.md                  ← AI 指南（本文）
├── README.md                  ← 给人看的说明
├── CHANGELOG.md               ← 变更日志
├── _templates/                ← 新项目模板
│   ├── AGENTS.md
│   ├── README.md
│   └── CHANGELOG.md
└── projects/                  ← 所有项目，每个独立文件夹
    └── <项目名>/
        ├── _source_readonly/    只读源文件（脚本仅读取）
        ├── _stage/              工作区 + archive
        ├── scripts/             处理脚本
        └── <文档三件套>          AGENTS.md + README.md + CHANGELOG.md
```

## 添加新项目

1. `mkdir projects/<项目名>/`
2. 数据放入 `_source_readonly/`
3. 从 `_templates/` 复制三份文档到项目根
4. 修改文档，与用户沟通需求
5. 按"沟通→一步→验证→确认→归档"逐步完成

## 查看现有项目

`ls projects/` 列出所有项目，每个项目内自带的 `README.md` 说明其用途。

# Agent4Abaqus

## 语言

[English](README.md) | [中文](README-ZH.md)

基于大语言模型（LLM）的智能 ABAQUS 仿真助手，采用模块化设计，支持灵活配置。

## 功能特点

- **自然语言生成 ABAQUS 脚本**：用自然语言描述仿真需求，Agent 自动生成可执行的 ABAQUS Python 脚本
- **两种工作模式**：
  - **统一模式(unified)**：生成完整的仿真流程脚本
  - **分阶段模式(stages)**：为每个 ABAQUS 模块（Part, Property, Assembly, Step, Load, Mesh, Job）生成分离的脚本
- **自动错误恢复**：自动检测 ABAQUS 执行错误并重新生成脚本
- **ABAQUS 技能库**：内置 ABAQUS Python 脚本编写最佳实践，避免常见错误
- **灵活配置**：所有设置通过 `config.json` 管理

## 项目架构

```
Agent4Abaqus/
├── config.json              # 配置文件
├── main.py                  # 主入口
├── agent/                   # 核心 Agent 模块
│   ├── agent.py            # 主 Agent 类
│   ├── planner.py          # 任务规划（LLM）
│   ├── code_generator.py   # 代码生成（LLM）
│   └── executor.py         # ABAQUS 脚本执行
├── parser/                  # 结果解析器
├── templates/              # ABAQUS Python 模板
├── skills/                 # ABAQUS 脚本技能
├── utils/                  # 工具模块
└── workspace/              # 工作目录
```

## 安装

1. 安装 Python 依赖：

```bash
pip install -r requirements.txt
```

2. 配置 `config.json`：

- 设置 LLM API 密钥（推荐使用 DeepSeek）
- 设置 ABAQUS 命令路径

## 快速开始

### 交互模式（推荐）

```bash
python main.py
```

然后输入仿真需求，例如：
```
创建一个10米长的简支梁，截面0.2x0.4m，承受100kN集中荷载
```

在交互模式下输入 `stages` 或 `unified` 可切换脚本模式。

### 命令行模式

```bash
# 仅生成脚本（推荐用于测试）
python main.py --input "创建一个简支梁" --case my_beam

# 生成并执行 ABAQUS
python main.py --input "创建一个简支梁" --case my_beam --execute
```

### 分阶段模式

在分阶段模式下，会为每个 ABAQUS 模块生成独立的脚本：

```bash
python main.py --input "创建板壳模型进行模态分析" --case plate_modal --execute
```

生成的脚本：
- `abq_part.py` - Part 模块（几何创建）
- `abq_property.py` - Property 模块（材料、截面）
- `abq_assembly.py` - Assembly 模块
- `abq_step.py` - Step 模块（分析步）
- `abq_load.py` - Load 模块（载荷、边界条件）
- `abq_mesh.py` - Mesh 模块
- `abq_job.py` - Job 模块

## 配置说明

所有设置都在 `config.json` 中：

```json
{
  "abaqus": {
    "command": "D:\\Software\\ABAQUS2020\\Commands\\abq2020.bat",
    "version": "2020",
    "working_dir": "workspace"
  },
  "llm": {
    "provider": "deepseek",
    "api_key": "your-api-key",
    "base_url": "https://api.deepseek.com",
    "model": "deepseek-chat",
    "temperature": 0.7,
    "max_tokens": 8000
  },
  "script": {
    "mode": "stages",
    "stages": ["part", "property", "assembly", "step", "interaction", "load", "mesh", "job"],
    "max_retries": 5
  }
}
```

## 命令行选项

| 选项 | 说明 |
|------|------|
| `--input`, `-i` | 用户需求（自然语言） |
| `--case` | 案例名称 |
| `--api-key` | LLM API 密钥 |
| `--no-execute` | 仅生成脚本，不执行 ABAQUS |
| `--stages` | 使用分阶段模式（每个模块独立脚本） |
| `--unified` | 使用统一模式（单个完整脚本） |

## ABAQUS 技能库

`skills/` 目录包含 ABAQUS Python 脚本编写的最佳实践：

- `skill_part.md` - Part 模块最佳实践
- `skill_property.md` - Property 模块最佳实践
- `skill_assembly.md` - Assembly 模块最佳实践
- `skill_step.md` - Step 模块最佳实践
- `skill_load.md` - 载荷和边界条件
- `skill_mesh.md` - 网格划分
- `skill_job.md` - 作业提交

## 工作原理

1. **任务规划**：LLM 分析用户需求，生成任务计划（JSON）
2. **脚本生成**：根据任务计划，LLM 生成 ABAQUS Python 脚本
3. **脚本执行**：通过 `abq2020 cae noGUI=script.py` 执行脚本
4. **错误检测**：检查 `.rpy` 和 `.rec` 文件中的错误
5. **自动重试**：遇到错误时，将错误信息返回给 LLM 重新生成脚本（最多重试 `max_retries` 次）

## 环境要求

- Python 3.7+
- ABAQUS 6.14 或更高版本
- LLM API 密钥

## 许可证

MIT License



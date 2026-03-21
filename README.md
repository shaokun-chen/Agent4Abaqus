# Agent4Abaqus

## Language

English | [中文](README-ZH.md)

An intelligent ABAQUS simulation assistant powered by Large Language Models (LLM), featuring modular design and flexible configuration.

## Features

- **Natural Language to ABAQUS Script**: Describe your simulation requirements in natural language, and the agent generates executable ABAQUS Python scripts
- **Two Working Modes**:
  - **Unified Mode**: Generate a complete script for the entire simulation process
  - **Stages Mode**: Generate separate scripts for each ABAQUS module (Part, Property, Assembly, Step, Load, Mesh, Job)
- **Automatic Error Recovery**: Automatically detects ABAQUS execution errors and regenerates scripts
- **ABAQUS Skills**: Built-in best practices for ABAQUS Python scripting to avoid common errors
- **Flexible Configuration**: All settings managed through `config.json`

## Architecture

```
Agent4Abaqus/
├── config.json              # Configuration file
├── main.py                  # Entry point
├── agent/                   # Core agent modules
│   ├── agent.py            # Main agent class
│   ├── planner.py          # Task planning (LLM)
│   ├── code_generator.py   # Script generation (LLM)
│   └── executor.py         # ABAQUS script execution
├── parser/                  # Result parsers
├── templates/              # ABAQUS Python templates
├── skills/                 # ABAQUS scripting skills
├── utils/                  # Utilities
└── workspace/              # Working directory
```

## Installation

1. Install Python dependencies:

```bash
pip install -r requirements.txt
```

2. Configure `config.json`:

- Set your LLM API key (DeepSeek recommended)
- Set ABAQUS command path

## Quick Start

### Interactive Mode (Recommended)

```bash
python main.py
```

Then enter your simulation requirements in natural language, e.g.:
```
Create a simply supported beam with length 10m, cross-section 0.2x0.4m, subjected to a concentrated load of 100kN
```

Type `stages` or `unified` in interactive mode to switch between modes.

### Command Line Mode

```bash
# Generate scripts only (recommended for testing)
python main.py --input "create a simply supported beam" --case my_beam

# Generate and execute ABAQUS
python main.py --input "create a simply supported beam" --case my_beam --execute
```

### Stages Mode

In stages mode, separate scripts are generated for each ABAQUS module:

```bash
python main.py --input "create a plate with modal analysis" --case plate_modal --execute
```

Generated scripts:
- `abq_part.py` - Part module (geometry creation)
- `abq_property.py` - Property module (materials, sections)
- `abq_assembly.py` - Assembly module
- `abq_step.py` - Step module (analysis steps)
- `abq_load.py` - Load module (loads, BCs)
- `abq_mesh.py` - Mesh module
- `abq_job.py` - Job module

## Configuration

All settings are in `config.json`:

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

## Command Line Options

| Option | Description |
|--------|-------------|
| `--input`, `-i` | User requirements (natural language) |
| `--case` | Case name |
| `--api-key` | LLM API key |
| `--no-execute` | Only generate scripts, don't execute ABAQUS |
| `--stages` | Use stages mode (separate scripts per module) |
| `--unified` | Use unified mode (single complete script) |

## ABAQUS Skills

The `skills/` directory contains best practices for ABAQUS Python scripting:

- `skill_part.md` - Part module best practices
- `skill_property.md` - Property module best practices
- `skill_assembly.md` - Assembly module best practices
- `skill_step.md` - Step module best practices
- `skill_load.md` - Load and boundary conditions
- `skill_mesh.md` - Mesh generation
- `skill_job.md` - Job submission

## How It Works

1. **Task Planning**: LLM analyzes user requirements and generates a task plan (JSON)
2. **Script Generation**: Based on task plan, LLM generates ABAQUS Python scripts
3. **Script Execution**: Execute scripts via `abq2020 cae noGUI=script.py`
4. **Error Detection**: Check `.rpy` and `.rec` files for errors
5. **Auto-Retry**: On errors, regenerate scripts with error context (up to `max_retries` times)

## Requirements

- Python 3.7+
- ABAQUS 6.14 or later
- LLM API key

## License

MIT License


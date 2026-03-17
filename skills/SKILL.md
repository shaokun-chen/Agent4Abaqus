# ABAQUS Python Script Skills

This directory contains best practices for generating correct ABAQUS Python scripts. The main SKILL.md provides an overview and quick reference, while detailed implementations are in stage-specific files.

## Structure

```
skills/
├── SKILL.md              # This file - overview and quick reference
├── skill_part.md         # Part module - geometry creation
├── skill_property.md     # Property module - materials, sections
├── skill_assembly.md     # Assembly module - instance creation
├── skill_step.md         # Step module - analysis steps
├── skill_load.md         # Load module - loads and boundary conditions
├── skill_mesh.md         # Mesh module - mesh generation
└── skill_job.md          # Job module - job submission
```

## Quick Index

| Stage | File | Description |
|-------|------|-------------|
| Part | [skill_part.md](skills/skill_part.md) | Geometry creation, sketches, 3D parts |
| Property | [skill_property.md](skills/skill_property.md) | Materials, sections, section assignments |
| Assembly | [skill_assembly.md](skills/skill_assembly.md) | Instance creation, transforms |
| Step | [skill_step.md](skills/skill_step.md) | Analysis steps, output requests |
| Load | [skill_load.md](skills/skill_load.md) | Loads, boundary conditions |
| Mesh | [skill_mesh.md](skills/skill_mesh.md) | Mesh controls, element types |
| Job | [skill_job.md](skills/skill_job.md) | Job creation, submission |

## Required Imports

### Unified Mode (all in one script)
```python
from abaqus import *
from abaqusConstants import *
import part
import sketch
import material
import section
import assembly
import step
import interaction
import load
import mesh
import job
```

### Stages Mode (one script per stage)
Each stage script needs specific imports - see individual skill files.

## Core Rules Summary

| Scenario | Wrong | Correct |
|----------|-------|---------|
| Open CAE | `mdb.openMdb()` | `openMdb(pathName=cae_file)` |
| BC/Load Set | `instance.Set(...)` | `rootAssembly.Set(...)` |
| Section | `region=part.cells` | First create Set, then `region=part.sets['Name']` |
| setElementType | `regions=part.sets` | `regions=part.cells` |
| setMeshControls | Usually NOT needed | If needed: `regions=part.sets['Name'].cells` |
| Pressure Load | `region=rootAssembly.sets` | `region=rootAssembly.surfaces` |
| Selection | `edges[0]`, `faces[0]` | `getByBoundingBox(...)` |

## Common Error Fixes

### Open CAE (stages mode)
```python
# Wrong - don't use mdb.openMdb or if statement
if cae_file:
    mdb.openMdb(pathName=cae_file)
else:
    mdb.Model(name='Model')

# Correct - use global function directly
openMdb(pathName=cae_file)
```

### Instance Set Error
```python
# Wrong - PartInstance has NO Set method!
instance.Set(faces=..., name='SetName')

# Correct - Use rootAssembly.Set()
rootAssembly.Set(faces=instance.faces.getByBoundingBox(...), name='SetName')
```

### Region Type Errors
```python
# Wrong - getByBoundingBox returns GeomSequence, not Region
region=part.cells.getByBoundingBox(...)

# Correct - Create Set first, then use Set
part.Set(cells=part.cells.getByBoundingBox(...), name='AllCells')
region=part.sets['AllCells']

# Wrong - setMeshControls needs CellArray
regions=part.sets['MeshRegion']

# Correct - Use .cells to get CellArray
regions=part.sets['MeshRegion'].cells
```

## Key Concepts

- **Part**: Part-level operations (SectionAssignment, mesh control)
- **PartInstance**: Assembly instance (NO Set method!)
- **rootAssembly**: Assembly-level operations (BC, Load) - has Set method
- **Surface**: Required for Pressure loads (NOT Set!)
- **Set**: Required for BC, ConcentratedForce, and section assignments

## Selection Methods

| Method | Returns | Use For |
|--------|---------|---------|
| `getByBoundingBox(...)` | GeomSequence | Selection |
| `.cells` | CellArray | setMeshControls, setElementType |
| `.faces`, `.edges`, `.vertices` | tuple | Accessing geometry |

## When to Use Set vs Surface

- **Set**: BC, ConcentratedForce, SectionAssignment
- **Surface**: Pressure load, Surface-to-surface contact

## Best Practices

1. Always use `getByBoundingBox()` instead of hardcoded indices like `[0]`, `[1]`
2. Create Sets before using them in operations
3. Use the correct region type for each operation
4. Add required imports for each stage
5. In stages mode, use `openMdb()` to continue from previous CAE file

## See Also

For detailed examples and error solutions for each stage, refer to the individual skill files listed above.

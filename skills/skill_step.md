# STEP Stage Skills

Create analysis steps (Static, Dynamic, etc.).

> **NOTE**: All parameters (timePeriod, initialInc, maxInc, etc.) should be adjusted based on actual requirements from task plan. The values shown in examples are for reference only.

## Required Imports

```python
from abaqus import *
from abaqusConstants import *
import step
```

## Overview

STEP stage creates analysis steps for the simulation. Steps define how the load is applied over time.

## Key Operations

### 1. Create Static Step
```python
# CRITICAL: Use the model name from cae_file, NOT 'Model'
# Get model name from task_plan or cae_filename
model = mdb.models['CylinderUniaxialCompression']  # Replace with actual model name

# Create static step (after Initial)
model.StaticStep(name='Step-1',
                previous='Initial',
                initialInc=0.1,
                maxInc=1.0,
                minInc=1e-8,
                nlgeom=OFF,
                timePeriod=1.0,
                description='Load step')
```

### 2. Alternative: Get model name dynamically
```python
# Get model name - should match the name used when creating the part
model_name = 'CylinderUniaxialCompression'  # From task_plan.model_name
model = mdb.models[model_name]
```

### 2. Alternative: Check existing step first
```python
model = mdb.models['Model']

# Delete existing step if exists
if 'Step-1' in model.steps.keys():
    del model.steps['Step-1']

# Create step with 'previous' parameter
model.StaticStep(name='Step-1',
                previous='Initial',  # NOT previousStepName!
                timePeriod=1.0,
                initialInc=0.1,
                maxInc=1.0)
```

### 3. Create Dynamic Step
```python
model.DynamicExplicitStep(name='Step-1',
                         previous='Initial',  # NOT previousStepName!
                         timePeriod=1.0,
                         description='Dynamic load')
```

### 4. Create Heat Transfer Step
```python
model.HeatTransferStep(name='Step-1',
                      previous='Initial',  # NOT previousStepName!
                      timePeriod=1.0,
                      description='Heat transfer')
```

## Common Errors & Solutions

### Error: `TypeError: keyword error on previousStepName`
```python
# Wrong - wrong parameter name!
model.StaticStep(name='Step-1', previousStepName='Initial', ...)  # ❌

# Correct - use 'previous' parameter
model.StaticStep(name='Step-1', previous='Initial', ...)  # ✅
```

### Error: `KeyError: fieldOutputRequests` or similar
```python
# Wrong - DON'T delete default fieldOutputRequests!
# ABAQUS creates default field output by default
# del model.fieldOutputRequests['F-Output-1']  # ❌ DON'T DO THIS!

# If you need to customize, edit the existing one
# DON'T create new one if default exists

# Correct - Use default field output (recommended)
# Just create step, field output is automatic

# Or modify existing:
model.fieldOutputRequests['F-Output-1'].setValues(...)
```

### Error: `Step object already exists`
```python
# Wrong - try to create step that might already exist
model.StaticStep(name='Step-1', ...)  # ❌ May already exist

# Correct - delete existing step first
if 'Step-1' in model.steps.keys():
    del model.steps['Step-1']
model.StaticStep(name='Step-1', ...)  # ✅
```

### Error: `Step name does not exist`
```python
# Wrong - previous step doesn't exist
model.StaticStep(name='Step-1', previous='NonExistent', ...)  # ❌

# Correct - use 'Initial'
model.StaticStep(name='Step-1', previous='Initial', ...)  # ✅
```

## CRITICAL: Parameter Names

| Wrong | Correct |
|-------|---------|
| `previousStepName='Initial'` | `previous='Initial'` |
| `previousStep='Initial'` | `previous='Initial'` |

## Required Imports
```python
from abaqus import *
from abaqusConstants import *
import step
```

## Quick Checklist

- [ ] CRITICAL: Use `previous='Initial'` NOT `previousStepName`
- [ ] Delete existing step if needed before creating
- [ ] Use 'Initial' as the first previous step
- [ ] DON'T delete default fieldOutputRequests - use default or modify existing
- [ ] DON'T delete default historyOutputRequests - use default or modify existing
- [ ] Save CAE file

## Output

STEP stage should create:
- Analysis steps
- Step configurations
- Updated CAE file

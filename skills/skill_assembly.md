# ASSEMBLY Stage Skills

Create part instances and position them in assembly.

> **NOTE**: All parameters (positions, rotations, instance names) should be adjusted based on actual requirements from task plan. The values shown in examples are for reference only.

## Required Imports

```python
from abaqus import *
from abaqusConstants import *
import assembly
```

## Overview

ASSEMBLY stage creates part instances from the PART stage and positions them in the assembly.

## Key Operations

### 1. Create Instance
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

# Create instance from part
rootAssembly.Instance(name='Part-1', 
                     part=model.parts['Part'],
                     dependent=ON)
```

### 2. Create Multiple Instances
```python
# Instance name must be unique
if 'Part-1' in rootAssembly.instances.keys():
    del rootAssembly.instances['Part-1']
rootAssembly.Instance(name='Part-1', part=model.parts['Part'], dependent=ON)

# Create instance of a different part
if 'Part-2' in rootAssembly.instances.keys():
    del rootAssembly.instances['Part-2']
rootAssembly.Instance(name='Part-2', part=model.parts['Part2'], dependent=ON)
```

### 3. Rotate/Translate Instance
```python
# Rotate instance
rootAssembly.rotate(instanceList=('Part-1',),
                   axisPoint=(0.0, 0.0, 0.0),
                   axisDirection=(0.0, 0.0, 1.0),
                   angle=90.0)

# Translate instance
rootAssembly.translate(instanceList=('Part-1',),
                      vector=(10.0, 0.0, 0.0))
```

## Common Errors & Solutions

### Error: `AttributeError: 'Assembly' has no attribute 'Instance'`
```python
# Wrong
rootAssembly.Instance(...)  # ❌

# Correct - 'Instance' is a method, not attribute
rootAssembly.Instance(name='Part-1', part=model.parts['Part'], dependent=ON)  # ✅
```

### Error: `Instance name already exists`
```python
# Wrong - directly create instance
rootAssembly.Instance(name='Part-1', ...)  # ❌ May already exist

# Correct - delete existing instance first
if 'Part-1' in rootAssembly.instances.keys():
    del rootAssembly.instances['Part-1']
rootAssembly.Instance(name='Part-1', ...)  # ✅
```

### Error: `KeyError: 'Part'`
```python
# Wrong - part doesn't exist
model.parts['NonExistentPart']  # ❌

# Correct - check part exists
if 'Part' in model.parts.keys():
    rootAssembly.Instance(name='Part-1', part=model.parts['Part'], dependent=ON)
```

## Required Imports
```python
from abaqus import *
from abaqusConstants import *
```

## Quick Checklist

- [ ] Check instance name doesn't already exist
- [ ] Use model.parts['PartName'] to reference part
- [ ] Set dependent=ON for mesh inheritance
- [ ] Save CAE file

## Output

ASSEMBLY stage should create:
- Part instances
- Instance positioning (rotation/translation)
- Updated CAE file

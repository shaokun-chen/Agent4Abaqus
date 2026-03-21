# Create Instance

Create part instances in assembly.

## Key Operations

### 0. Import Required Modules
```python
import assembly
```

### 1. Create Single Instance
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

# Delete existing instance first
if 'Part-1' in rootAssembly.instances.keys():
    del rootAssembly.instances['Part-1']

# Create instance
rootAssembly.Instance(
    name='Part-1',
    part=model.parts['Part'],
    dependent=ON
)
```

### 2. Create Multiple Instances
```python
# Instance for Part-1
if 'Part-1' in rootAssembly.instances.keys():
    del rootAssembly.instances['Part-1']
rootAssembly.Instance(name='Part-1', part=model.parts['Part'], dependent=ON)

# Instance for Part-2
if 'Part-2' in rootAssembly.instances.keys():
    del rootAssembly.instances['Part-2']
rootAssembly.Instance(name='Part-2', part=model.parts['Part2'], dependent=ON)
```

## Quick Checklist

- [ ] Check/delete existing instance first
- [ ] Use dependent=ON for mesh inheritance
- [ ] Save CAE file

## Output

Creates part instances.

# Temperature Boundary Condition

Apply temperature boundary condition.

## Key Operations

### 0. Import Required Modules
```python
import load
```

### 1. Apply Temperature
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

model.Temperature(
    name='Temp-1',
    createStepName='Step-1',
    region=rootAssembly.sets['Set-1'],
    magnitude=100.0
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Applies temperature boundary condition.

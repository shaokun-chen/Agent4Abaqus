# Static Step

Create static analysis step.

## Key Operations

### 0. Import Required Modules
```python
import step
```

### 1. Create Static Step
```python
model = mdb.models['Model']

# Delete existing Initial step if needed
if 'Initial' in model.steps.keys():
    del model.steps['Initial']

# Create static step
model.StaticStep(
    name='Step-1',
    previous='Initial',
    timePeriod=1.0,
    initialInc=0.1,
    maxInc=1.0,
    minInc=1e-8,
    nlgeom=OFF
)
```

### 2. With Large Displacement
```python
model.StaticStep(
    name='Step-1',
    previous='Initial',
    timePeriod=1.0,
    initialInc=0.1,
    nlgeom=ON
)
```

## Quick Checklist

- [ ] nlgeom=ON for large displacement
- [ ] Save CAE file

## Output

Creates static analysis step.

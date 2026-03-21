# Dynamic Explicit Step

Create dynamic explicit analysis step.

## Key Operations

### 0. Import Required Modules
```python
import step
```

### 1. Create Dynamic Explicit Step
```python
model = mdb.models['Model']

# Create dynamic explicit step
model.DynamicExplicitStep(
    name='Step-1',
    previous='Initial',
    timePeriod=1.0,
    maxIncrement=None,
    scaleFactor=None
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Creates dynamic explicit step.

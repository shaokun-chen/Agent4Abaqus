# Moment Load

Apply moment (torque) load.

## Key Operations

### 1. Apply Moment
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

model.Moment(
    name='Moment-1',
    createStepName='Step-1',
    region=rootAssembly.sets['LoadPoint'],
    cm1=0.0, cm2=0.0, cm3=1000.0  # N-mm
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Applies moment load.

# Gravity

Apply gravity (body force) load.

## Key Operations

### 1. Apply Gravity
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

model.Gravity(
    name='Gravity',
    createStepName='Step-1',
    region=rootAssembly.sets['AllElements'],
    comp1=0.0,
    comp2=-9.81,
    comp3=0.0
)
```

## Quick Checklist

- [ ] Use sets['AllElements'] for full model
- [ ] Save CAE file

## Output

Applies gravity load.

# Body Force

Apply body force (gravity, etc.).

## Key Operations

### 1. Apply Gravity
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

# Apply gravity acceleration
model.Gravity(
    name='Gravity',
    createStepName='Step-1',
    region=rootAssembly.sets['AllElements'],
    comp1=0.0, comp2=-9.8, comp3=0.0
)
```

### 2. Body Force
```python
model.BodyForce(
    name='BodyForce-1',
    createStepName='Step-1',
    region=rootAssembly.sets['AllElements'],
    magnitude1=1000.0
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Applies body force.

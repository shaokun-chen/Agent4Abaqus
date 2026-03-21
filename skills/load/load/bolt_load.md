# Bolt Load

Apply bolt load to pre-load bolts.

## Key Operations

### 1. Apply Bolt Load
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

model.BoltLoad(
    name='Bolt-1',
    createStepName='Step-1',
    region=rootAssembly.sets['BoltRegion'],
    magnitude=10000.0,
    boltMethod=APPLY_FORCE
)
```

### 2. Apply Bolt Adjustment
```python
model.BoltLoad(
    name='Bolt-Adjust',
    createStepName='Step-1',
    region=rootAssembly.sets['BoltRegion'],
    magnitude=0.1,
    boltMethod=ADJUST_LENGTH
)
```

## Quick Checklist

- [ ] Create Set first for bolt region
- [ ] Use APPLY_FORCE or ADJUST_LENGTH method
- [ ] Save CAE file

## Output

Applies bolt load.

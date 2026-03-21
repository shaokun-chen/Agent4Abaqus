# MPC Constraint

Create multi-point constraint (MPC).

## Key Operations

### 1. Create MPC
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

# MPC types: BEAM, PIN, TRANSFORM, etc.
model.MPC(
    name='MPC-1',
    mpcType=BEAM,
    surface=rootAssembly.surfaces['Surface-1'],
    controlPoint=rootAssembly.sets['RP-Set']
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Creates MPC constraint.

# Tie Constraint

Create tie constraint to weld surfaces together.

## Key Operations

### 1. Create Tie
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly
instance1 = rootAssembly.instances['Part-1']
instance2 = rootAssembly.instances['Part-2']

# Create surfaces
surface1 = rootAssembly.Surface(
    side1Faces=instance1.faces.getByBoundingBox(...),
    name='TieSurface1'
)

surface2 = rootAssembly.Surface(
    side1Faces=instance2.faces.getByBoundingBox(...),
    name='TieSurface2'
)

# Create tie constraint
model.Tie(
    name='Tie-1',
    main=surface1,
    secondary=surface2,
    positionTolerance=0.0,
    adjust=ON,
    constraint=KINEMATIC
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Creates tie constraint.

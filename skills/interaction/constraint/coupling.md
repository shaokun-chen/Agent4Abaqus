# Coupling Constraint

Create coupling constraint between reference point and region.

## Key Operations

### 1. Create Coupling
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly
instance = rootAssembly.instances['Part-1']

# Create reference point
rp = rootAssembly.ReferencePoint(point=(5.0, 0.0, 0.0))
rootAssembly.Set(referencePoints=(rp,), name='RP-Set')

# Create surface
surface = rootAssembly.Surface(
    side1Faces=instance.faces.getByBoundingBox(...),
    name='CouplingSurface'
)

# Create coupling
model.Coupling(
    name='Coupling-1',
    controlPoint=rootAssembly.sets['RP-Set'],
    surface=surface,
    influenceRadius=WHOLE_SURFACE,
    couplingType=KINEMATIC
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Creates coupling constraint.

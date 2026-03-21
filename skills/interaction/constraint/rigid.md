# Rigid Body Constraint

Create rigid body constraint.

## Key Operations

### 1. Create Rigid Body
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly
instance = rootAssembly.instances['Part-1']

# Create surface for rigid body
refSurface = rootAssembly.Surface(
    side1Faces=instance.faces.getByBoundingBox(...),
    name='RigidSurface'
)

model.RigidBody(
    name='RigidBody-1',
    surface=refSurface,
    attachToRegion=ON
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Creates rigid body constraint.

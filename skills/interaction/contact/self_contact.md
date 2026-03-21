# Self-Contact

Create self-contact interaction.

## Key Operations

### 1. Self-Contact
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly
instance = rootAssembly.instances['Part-1']

# Create surface
contactSurface = rootAssembly.Surface(
    side1Faces=instance.faces.getByBoundingBox(...),
    name='ContactSurface'
)

# Self-contact uses same surface for main and secondary
model.SurfaceToSurfaceContactExp(
    name='SelfContact',
    createStepName='Step-1',
    main=contactSurface,
    secondary=contactSurface,
    sliding=FINITE,
    interactionProperty='Frictionless'
)
```

## Quick Checklist

- [ ] Use same surface for main and secondary
- [ ] Save CAE file

## Output

Creates self-contact interaction.

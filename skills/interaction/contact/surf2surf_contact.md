# Surface-to-Surface Contact

Create surface-to-surface contact interaction.

## Key Operations

### 1. Create Contact Property
```python
model = mdb.models['Model']

# Frictionless contact
model.ContactProperty('Frictionless')
model.contactProperties['Frictionless'].NormalBehavior(
    pressureOverclosure=EXPONENTIAL,
    maxStiffness=None,
    table=((1e10, 0.0),),
    allowSeparation=ON
)
```

### 2. Create Surface-to-Surface Contact
```python
rootAssembly = model.rootAssembly
instance1 = rootAssembly.instances['Part-1']
instance2 = rootAssembly.instances['Part-2']

# Create surfaces on rootAssembly
masterSurface = rootAssembly.Surface(
    side1Faces=instance1.faces.getByBoundingBox(...),
    name='MasterSurface'
)

slaveSurface = rootAssembly.Surface(
    side1Faces=instance2.faces.getByBoundingBox(...),
    name='SlaveSurface'
)

# Detect ABAQUS version
import abaqus
version = int(abaqus.__version__.split('.')[0])

if version >= 2023:
    model.SurfaceToSurfaceContactExp(
        name='Contact-1',
        createStepName='Step-1',
        main=masterSurface,
        secondary=slaveSurface,
        sliding=FINITE,
        interactionProperty='Frictionless'
    )
else:
    model.SurfaceToSurfaceContactExp(
        name='Contact-1',
        createStepName='Step-1',
        master=masterSurface,
        slave=slaveSurface,
        sliding=FINITE,
        interactionProperty='Frictionless'
    )
```

## Quick Checklist

- [ ] Create surface on rootAssembly (NOT instance)
- [ ] Save CAE file

## Output

Creates surface-to-surface contact.

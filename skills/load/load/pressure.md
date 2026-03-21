# Pressure Load

Apply pressure load on surface.

## Key Operations

### 1. Apply Pressure
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly
instance = rootAssembly.instances['Part-1']

# Create surface on rootAssembly (NOT instance)
rootAssembly.Surface(
    side1Faces=instance.faces,
    name='PressureSurface'
)

# Apply pressure
model.Pressure(
    name='Pressure-1',
    createStepName='Step-1',
    region=rootAssembly.surfaces['PressureSurface'],
    magnitude=100000.0,  # Pa
    distributionType=UNIFORM
)
```

## Quick Checklist

- [ ] Use rootAssembly.Surface() (NOT Set)
- [ ] magnitude > 0.0 means push force, < 0.0 means pull force
- [ ] Use surfaces['Name'] for region
- [ ] Save CAE file

## Output

Applies pressure load.

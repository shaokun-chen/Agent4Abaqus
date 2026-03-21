# Line Load

Apply line load on edge.

## Key Operations

### 1. Apply Line Load
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly
instance = rootAssembly.instances['Part-1']

# Create edge on rootAssembly
rootAssembly.Set(
    edges=instance.edges.getByBoundingBox(...),
    name='LoadEdge'
)

# Apply line load
model.LineLoad(
    name='LineLoad-1',
    createStepName='Step-1',
    region=rootAssembly.sets['LoadEdge'],
    magnitude=100.0
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Applies line load.

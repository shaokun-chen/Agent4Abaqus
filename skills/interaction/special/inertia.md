# Inertia

Define inertia (mass, rotary inertia).

## Key Operations

### 1. Create Inertia
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

# Create inertia
model.Inertia(
    name='Inertia-1',
    region=rootAssembly.sets['AllNodes'],
    mass=100.0
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Creates inertia definition.

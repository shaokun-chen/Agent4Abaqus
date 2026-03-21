# Density

Define material density for mass properties.

## Key Operations

### 0. Import Required Modules
```python
import material
```

### 1. Add Density
```python
material = mdb.models['Model'].materials['Steel']

# Density in kg/m^3
material.Density(table=((7850.0, ), ))
```

## Quick Checklist

- [ ] Use kg/m^3 for density
- [ ] Save CAE file

## Output

Creates density definition.

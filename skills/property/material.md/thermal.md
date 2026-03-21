# Thermal Properties

Define thermal material properties.

## Key Operations

### 0. Import Required Modules
```python
import material
```


### 1. Conductivity
```python
material = mdb.models['Model'].materials['Steel']

# Thermal conductivity (W/m-K)
material.Conductivity(table=((50.0, ), ))
```

### 2. Specific Heat
```python
# Specific heat (J/kg-K)
material.SpecificHeat(table=((500.0, ), ))
```

### 3. Expansion
```python
# Thermal expansion coefficient (1/K)
material.Expansion(table=((1.2e-5, ), ))
```

## Quick Checklist

- [ ] Use consistent units
- [ ] Save CAE file

## Output

Creates thermal material definition.

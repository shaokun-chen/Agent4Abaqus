# Create Pattern

Create patterns (linear, radial) of instances.

## Key Operations

### 0. Import Required Modules
```python
import assembly
```

### 1. Linear Pattern
```python
rootAssembly = mdb.models['Model'].rootAssembly

# Create linear pattern
rootAssembly.LinearInstancePattern(
    instanceList=('Part-1',),
    direction1=(1.0, 0.0, 0.0),
    direction2=(0.0, 1.0, 0.0),
    number1=5,
    number2=3,
    spacing1=2.0,
    spacing2=2.0
)
```

### 2. Radial Pattern
```python
# Create radial pattern
rootAssembly.RadialInstancePattern(
    instanceList=('Part-1',),
    point=(0.0, 0.0, 0.0),
    axis=(0.0, 0.0, 1.0),
    number=6,
    angle=60.0
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Creates instance patterns.

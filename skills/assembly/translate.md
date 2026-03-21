# Translate Instance

Translate (move) instance position.

## Key Operations

### 0. Import Required Modules
```python
import assembly
```

### 1. Translate
```python
rootAssembly = mdb.models['Model'].rootAssembly

# Translate instance
rootAssembly.translate(
    instanceList=('Part-1',),
    vector=(10.0, 0.0, 0.0)
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Translates instance position.

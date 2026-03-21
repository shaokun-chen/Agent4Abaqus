# Assembly Mesh

Generate mesh on assembly.

## Key Operations

### 0. Import Required Modules
```python
import mesh
```

### 1. Generate Assembly Mesh
```python
assembly = mdb.models['Model'].rootAssembly

# Generate mesh on all instances
assembly.generateMesh()
```

## Quick Checklist

- [ ] Generate mesh on parts first
- [ ] Save CAE file

## Output

Generates mesh on assembly.

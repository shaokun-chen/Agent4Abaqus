# Shell-to-Solid Coupling

Create shell-to-solid coupling constraint.

## Key Operations

### 1. Create Shell-to-Solid
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

# Shell-to-solid coupling
model.ShellToSolidCoupling(
    name='ShellSolid-1',
    shellRegion=rootAssembly.sets['ShellSet'],
    solidRegion=rootAssembly.sets['SolidSet'],
    positionTolerance=0.0
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Creates shell-to-solid coupling.

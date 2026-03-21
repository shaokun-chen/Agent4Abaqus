# Solid Section

Create homogeneous solid section.

## Key Operations

### 0. Import Required Modules
```python
import section
```

### 1. Create Solid Section
```python
model = mdb.models['Model']

# Homogeneous solid section
model.HomogeneousSolidSection(
    name='SolidSection',
    material='Steel',
    thickness=1.0
)
```

## Quick Checklist

- [ ] Material must exist first
- [ ] If set is needed, use 'edges' to select geometry
- [ ] Don't use *SolidSection for CompositeLayup
- [ ] Save CAE file

## Output

Creates solid section definition.

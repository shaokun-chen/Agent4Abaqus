# Spring

Define spring elements.

## Key Operations

### 1. Create Spring
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

# Connect two points with spring
model.Spring(
    name='Spring-1',
    region=rootAssembly.sets['NodeSet1'],
    region2=rootAssembly.sets['NodeSet2'],
    behavior=None,
    table=((1000.0, ),)  # stiffness
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Creates spring element.

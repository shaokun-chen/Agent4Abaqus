# Heat Transfer Step

Create heat transfer analysis step.

## Key Operations

### 0. Import Required Modules
```python
import step
```

### 1. Create Heat Transfer Step
```python
model = mdb.models['Model']

# Create heat transfer step
model.HeatTransferStep(
    name='Step-Heat',
    previous='Initial',
    timePeriod=100.0,
    initialInc=1.0,
    maxInc=10.0,
    deltmx=100.0,
    meshrefinement=MESHEVERYGEOMSTEP
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Creates heat transfer step.

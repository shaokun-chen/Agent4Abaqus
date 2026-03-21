# General Contact

Create general contact interaction.

## Key Operations

### 1. General Contact
```python
model = mdb.models['Model']

# Create general contact
model.ContactStd(
    name='GeneralContact',
    createStepName='Step-1',
    interactionProperty='Frictionless',
    sliding=FINITE
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Creates general contact interaction.

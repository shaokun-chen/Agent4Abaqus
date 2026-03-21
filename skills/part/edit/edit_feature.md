# Edit Feature

Modify or edit existing part features.

## Key Operations

### 1. Delete Feature
```python
part = mdb.models['Model'].parts['Part']

# Delete feature by name
if 'Feature-1' in part.features.keys():
    del part.features['Feature-1']
```

### 2. Suppress Feature
```python
# Suppress feature
part.features['Feature-1'].suppress()

# Resume feature
part.features['Feature-1'].resume()
```

## Quick Checklist

- [ ] Check feature exists before editing
- [ ] Save CAE file

## Output

Modifies part features.

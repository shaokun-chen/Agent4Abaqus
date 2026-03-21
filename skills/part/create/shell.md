# Create Shell Part

Create 2D shell or surface parts.

## Key Operations

### 0. Import Required Modules
```python
import part
```

### 1. Create 2D Shell from Sketch
```python
model = mdb.models['Model']

# Create sketch
sketch = model.ConstrainedSketch(name='Sketch-Shell', sheetSize=20.0)
sketch.rectangle(point1=(0, 0), point2=(10, 5))

# Create shell part
part = model.Part(name='ShellPart', dimensionality=THREE_D, type=DEFORMABLE_BODY)
part.BaseShell(sketch=sketch)
```

### 2. Create 2D Planar Part
```python
sketch = model.ConstrainedSketch(name='Sketch-2D', sheetSize=20.0)
sketch.circle(center=(0, 0), radius=5)

part = model.Part(name='Plate2D', dimensionality=TWO_D_PLANAR, type=DEFORMABLE_BODY)
part.BaseShell(sketch=sketch)
```

## Quick Checklist

- [ ] Use THREE_D with BaseShell for thin shells
- [ ] Use TWO_D_PLANAR for 2D planar analysis
- [ ] Save CAE file

## Output

Creates shell/surface part geometry.

# Orientation

Define material and section orientation for parts.

## Key Operations

### 1. Create Orientation with Local Axes
```python
part = mdb.models['Model'].parts['Part']

# Define orientation using 2 points
part orientations(
    name='MaterialOrientation',
    region=part.sets['AllFaces'],
    localAxis=AXIS_1,
    axis=AXIS_3,
    origin=(0, 0, 0)
)
```

### 2. Assign Orientation to Section
```python
# For shell sections
section = mdb.models['Model'].sections['ShellSection']
section.preIntegrate = OFF
section.assignmentIntensityRatio = 0.5
section.storeLocalScheme = 1

# Set orientation
section.LocalAxis = N1
section.SecondAxis = N2
```

### 3. Using Orientation in SectionAssignment
```python
# With orientation
part.SectionAssignment(
    region=part.sets['AllFaces'],
    sectionName='ShellSection',
    offset=0.0,
    offsetType=MIDDLE_SURFACE,
    offsetField='',
    thicknessAssignment=FROM_SECTION,
    orientation='MaterialOrientation'
)
```

## Quick Checklist

- [ ] Define orientation before section assignment
- [ ] Confirm axis direction (AXIS_1, AXIS_2, AXIS_3)
- [ ] Use local coordinate system for anisotropic materials
- [ ] Save CAE file

## Output

Defines material and section orientation.

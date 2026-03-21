# Analysis Output Requests

Configure field and history output requests.

## Key Operations

### 0. Import Required Modules
```python
import step
```

### 1. Field Output Request
```python
model = mdb.models['Model']

# Field output - reduce frequency
model.FieldOutputRequest(
    name='F-Output-1',
    createStepName='Step-1',
    variables=('S', 'E', 'U', 'RF', 'CF'),
    frequency=10
)
```

### 2. History Output Request
```python
# History output - at every increment
model.HistoryOutputRequest(
    name='H-Output-1',
    createStepName='Step-1',
    variables=('U1', 'RF1'),
    region=model.rootAssembly.sets['LoadPoint'],
    frequency=1
)
```

## Quick Checklist

- [ ] Must Import step module
- [ ] DO NOT use historyOutputRequests for Frequency/Buckle steps
- [ ] Save CAE file
- [ ] variables should matching step type
    - [ ] for static and dynamic step, variables are S, E, U, RF, CF.
    - [ ] for frequency step, variables are U1, U2, U3, RF1, RF2, RF3.
    - [ ] for buckling step, variables are U1, U2, U3, RF1, RF2, RF3.
    - [ ] for heat transfer step, variables are NT, HFL, HT.
    - [ ] for coupling-temp-disp step, variables are U1, U2, U3, RF1, RF2, RF3, NT, HFL, HT.


## Output

Configures output requests.

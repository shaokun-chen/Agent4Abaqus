# JOB Stage Skills

Create and submit analysis job.

> **NOTE**: All parameters (job name, memory settings, numCpus) should be adjusted based on actual requirements from task plan. The values shown in examples are for reference only.

## Required Imports

```python
from abaqus import *
from abaqusConstants import *
import job
```

## Overview

JOB stage creates an analysis job, writes input file, and submits the job for analysis.

## Key Operations

### 1. Create Job
```python
model = mdb.models['Model']

# Delete existing job if exists
if 'Job-1' in mdb.jobs.keys():
    del mdb.jobs['Job-1']

# Create job
mdb.Job(name='Job-1',
        model='Model',
        description='Analysis job',
        type=ANALYSIS,
        atTime=None,
        waitMinutes=0,
        waitHours=0,
        queue=None,
        memory=90,
        memoryUnits=PERCENTAGE,
        getMemoryFromAnalysis=True,
        explicitPrecision=SINGLE,
        nodalOutputPrecision=SINGLE,
        echoPrint=OFF,
        modelPrint=OFF,
        contactPrint=OFF,
        historyPrint=OFF,
        userSubroutine=OFF,
        scratch='',
        resultsFormat=ODB,
        parallelizationMethodExplicit=DOMAIN,
        numDomains=1,
        activateLoadBalancing=False,
        multiprocessingMode=DEFAULT,
        numCpus=1)
```

### 2. Write Input File
```python
# Write input file without submitting
mdb.jobs['Job-1'].writeInput(consistencyChecking=OFF)
```

### 3. Submit Job
```python
# Submit job for analysis
mdb.jobs['Job-1'].submit()
mdb.jobs['Job-1'].waitForCompletion()
```

### 4. Monitor Job Status
```python
# Check job status
print(mdb.jobs['Job-1'].status)

# Possible statuses:
# SUBMITTED, RUNNING, COMPLETED, ABORTED, TERMINATED
```

## Common Errors & Solutions

### Error: `Job name already exists`
```python
# Wrong - directly create job
mdb.Job(name='Job-1', ...)  # ❌ May already exist

# Correct - delete existing job first
if 'Job-1' in mdb.jobs.keys():
    del mdb.jobs['Job-1']
mdb.Job(name='Job-1', ...)  # ✅
```

### Error: `Cannot submit job: model has no mesh`
```python
# Wrong - mesh doesn't exist
mdb.jobs['Job-1'].submit()  # ❌ No mesh

# Correct - generate mesh first
assembly = mdb.models['Model'].rootAssembly
assembly.generateMesh()  # ✅ Generate mesh
mdb.jobs['Job-1'].submit()
```

### Error: `Cannot submit job: model has no steps`
```python
# Wrong - no analysis step
mdb.jobs['Job-1'].submit()  # ❌ No step

# Correct - create analysis step first
mdb.models['Model'].StaticStep(name='Step-1', previousStep='Initial', ...)
mdb.jobs['Job-1'].submit()
```

### Error: `Cannot submit job: part has no section`
```python
# Wrong - section not assigned
mdb.jobs['Job-1'].submit()  # ❌ No section

# Correct - assign section in PROPERTY stage
part.SectionAssignment(region=part.sets['AllCells'], sectionName='SteelSection')
mdb.jobs['Job-1'].submit()
```

## Required Imports
```python
from abaqus import *
from abaqusConstants import *
```

## Quick Checklist

- [ ] Check/delete existing job with same name
- [ ] Ensure mesh exists before submission
- [ ] Ensure steps exist before submission
- [ ] Ensure sections are assigned
- [ ] Save CAE file

## Output

JOB stage should create:
- Job definition
- INP input file (via writeInput)
- Submitted job (if requested)
- Status monitoring

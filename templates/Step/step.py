"""Step Template"""

from typing import Dict, Any


def create_static_step(
    model_name: str = 'Model',
    step_name: str = 'Step-1',
    previous_step: str = 'Initial',
    description: str = 'Static analysis'
) -> str:
    """
    Create static analysis step

    Args:
        model_name: Model name
        step_name: Step name
        previous_step: Previous step
        description: Description

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Static Step
# ============================================================================
print("Creating static step...")

# Create static general step
mdb.models['{model_name}'].StaticStep(
    name='{step_name}',
    previous='{previous_step}',
    description='{description}',
    timePeriod=1.0,
    timeIncrementationMethod=AUTOMATIC,
    maxNumInc=100,
    initialInc=0.1,
    minInc=1e-05,
    maxInc=0.1,
    matrixSolver=SOLVER_DEFAULT,
    matrixStorage=USE_SOLVER_DEFAULT,
    solutionTechnique=FULL_NEWTON,
    nlgeom=OFF,
    adiabatic=OFF,
    secondOrderAccuracy=OFF,
    initialConditions=ON,
    maxNumIterations=50,
    scaleLoad=1.0,
    maintainAttributes=OFF,
    adaptiveDamping=OFF,
    stabilizationMethod=NONE,
    continueDampingFactors=OFF,
    calculateFrequency=OFF,
    extrapolation=LINEAR,
    linearBulkViscosity=0.06,
    quadraticBulkViscosity=1.0,
    amplitude=RAMP,
    utol=1e-05,
    cetol=0.005,
    rtol=0.005,
    dmax=0.1,
    maxDisp=0.0,
    initialIncType=DEFAULT,
    minIncType=DEFAULT,
    maxIncType=DEFAULT,
    numDirectCycles=0,
    numUserCycles=0,
    timePeriod=1.0,
    maxNumInc=100,
    initialInc=0.1,
    minInc=1e-05,
    maxInc=0.1
)

print("Static step created: " + '{step_name}')
'''
    return code


def create_frequency_step(
    model_name: str = 'Model',
    step_name: str = 'Frequency',
    previous_step: str = 'Initial',
    num_eigenvalues: int = 10
) -> str:
    """
    Create frequency analysis step

    Args:
        model_name: Model name
        step_name: Step name
        previous_step: Previous step
        num_eigenvalues: Number of eigenvalues

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Frequency Step
# ============================================================================
print("Creating frequency step...")

# Create frequency step
mdb.models['{model_name}'].FrequencyStep(
    name='{step_name}',
    previous='{previous_step}',
    description='Frequency analysis',
    numEigen={num_eigenvalues},
    eigensolver=Lanczos,
    acousticCoupling=ON,
    normalizations=DISPLACEMENT,
    simScale=1.0,
    minEigen=0.0,
    maxEigen=1e+36,
    maxIterations=30,
    matrixStorage=SOLVER_DEFAULT,
    residualTolerance=1e-08,
    relativeTolerance=1e-08,
    numEigen={num_eigenvalues},
    eigensolver=Lanczos,
    acousticCoupling=ON,
    normalizations=DISPLACEMENT,
    simScale=1.0,
    minEigen=0.0,
    maxEigen=1e+36,
    maxIterations=30,
    matrixStorage=SOLVER_DEFAULT,
    residualTolerance=1e-08,
    relativeTolerance=1e-08
)

print("Frequency step created: " + '{step_name}')
print("  Number of eigenvalues: " + str({num_eigenvalues}))
'''
    return code

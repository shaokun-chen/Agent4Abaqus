# Generate demand.json

Generate demand.json based on user requirements for ABAQUS simulation.

## Key Operations

### 1. demand.json Structure
```json
{
    "general": {
        "unit_system": "SI" | "mm-t-s" | "cm-g-s",
        "cae_name": "ModelName",           // CAE file name (without .cae extension)
        "model_name": "ModelName",         // ABAQUS model name (mdb.models['ModelName'])
        "description": "Simulation description"  // Brief description of the simulation task
    },
    "part": {
        "type": "solid" | "shell" | "wire",
        "geometry": "description of geometry",
        "dimensions": {
            "length": value,
            "width": value,
            "height": value
        }
    },
    "property": {
        "materials": [
            {
                "name": "Steel",
                "type": ["elastic", "density"],  // support multiple types: elastic, elastic_lamina, plastic, hyperelastic, density
                "properties": {
                    // For elastic isotropic: E, nu
                    // For elastic lamina: E1, E2, nu12, G12, G13, G23
                    // For plastic: E, nu, yield_strength, hardening
                    // For density: rho (usually combined with elastic)
                    // For hyperelastic: neo-hookean, mooney-rivlin, etc.
                    // For heat transfer: k, c_p (coupling-temp-disp use thermal expansion: alpha)
                    "E": 200000.0,  // MPa for mm-t-s, Pa for SI
                    "nu": 0.3,
                    "rho": 7.85e-9  // ton/mm³ for mm-t-s, kg/m³ for SI
                }
            },
            {
                "name": "CarbonFiber",
                "type": ["elastic_lamina"],  // single type as list
                "properties": {
                    "E1": 140000.0,  // MPa
                    "E2": 10000.0,
                    "nu12": 0.3,
                    "G12": 5000.0,
                    "G13": 5000.0,
                    "G23": 3000.0,
                    "rho": 1.6e-9
                }
            }
        ],
        "section": {
            "type": "solid" | "shell" | "beam" | "composite",
            "name": "SectionName"
        },
        "assign": [
            {
                "part": "PartName",
                "section": "SectionName"
            }
        ]
    },
    "assembly": {
        "parts": ["Part-1", "Part-2"],
        "instances": ["Part-1-1", "Part-2-1"]
    },
    "step": {
        "type": "static" | "implicit_dynamic" | "explicit_dynamic" | "frequency" | "heat_transfer" | "buckle" | "coupling-temp-disp",
        "name": "Step-1",
        "time_period": value,
        "nlgeom": "on" | "off"
    },
    "load": {
        "boundary_conditions": [...],
        "forces": [...],
        "pressures": [...]
    },
    "mesh": {
        "element_type": "C3D8R" | "S4R" | "B31",
        "size": value
    },
    "job": {
        "name": "Job-1",
        "description": "Job description"
    }
}
```

### 2. Unit System Selection

| Physical Quantity | SI (m-kg-s) | mm-t-s | cm-g-s |
|-------------------|-------------|--------|--------|
| Length | m | mm | cm |
| Mass | kg | ton (1000 kg) | g |
| Time | s | s | s |
| Force | N | N | dyne (10^-5 N) |
| Stress/Pressure | Pa (N/m²) | MPa (N/mm²) | dyne/cm² |
| Elastic Modulus | Pa | MPa | dyne/cm² |
| Density | kg/m³ | ton/mm³ | g/cm³ |
| Energy | J | N·mm | erg |
| Temperature | K | K | K |
| Thermal Expansion | 1/K | 1/K | 1/K |

**Recommendations:**
- **SI (m-kg-s)**: For large structures, aerospace, civil engineering
- **mm-t-s**: For mechanical parts, automotive, most engineering (recommended)
- **cm-g-s**: For small components, microelectronics, laboratory scale

### 3. Extract Information from Requirements

#### Part Type
- **Solid**: "block", "cylinder", "cube", "3D part", "volume"
- **Shell**: "plate", "sheet", "panel", "shell", "thin wall"
- **Wire**: "beam", "bar", "rod", "line", "1D part"

#### Material Properties
- **Elastic isotropic**: "elastic", "linear elastic", "Young's modulus", "modulus", "E", "nu"
- **Elastic lamina (orthotropic)**: "lamina", "composite", "orthotropic", "E1", "E2", "G12", "fiber"
- **Elastic engineering constants**: "engineering constants", "E1", "E2", "E3", "nu12", "G12", "G13", "G23"
- **Plastic**: "plastic", "yield strength", "hardening", "plasticity"
- **Hyperelastic**: "hyperelastic", "rubber", "elastic rubber", "Neo-Hookean", "Mooney-Rivlin"
- **Density**: "density", "rho", "mass", often combined with elastic materials
- **Mixed materials**: Can define multiple materials in the "materials" array

#### Step Type
- **Static**: "static", "steady-state", "equilibrium"
- **Dynamic**: "dynamic", "transient", "time-dependent"
- **Frequency**: "modal", "frequency", "natural frequency", "vibration"

### 4. Example demand.json

#### Example 1: Solid Block under Tension (mm-t-s)
```json
{
    "general": {
        "unit_system": "mm-t-s",
        "cae_name": "BlockTension",
        "model_name": "BlockTension",
        "description": "Simple tension analysis of rectangular block"
    },
    "part": {
        "type": "solid",
        "geometry": "rectangular block",
        "dimensions": {
            "length": 100.0,
            "width": 50.0,
            "height": 20.0
        }
    },
    "property": {
        "materials": [
            {
                "name": "Steel",
                "type": "elastic",
                "properties": {
                    "E": 200000.0,
                    "nu": 0.3,
                    "rho": 7.85e-9
                }
            }
        ],
        "section": {
            "type": "solid",
            "name": "SteelSection"
        },
        "assign": [
            {
                "part": "Block",
                "section": "SteelSection"
            }
        ]
    },
    "assembly": {
        "parts": ["Block"],
        "instances": ["Block-1"]
    },
    "step": {
        "type": "static",
        "name": "Step-1",
        "time_period": 1.0,
        "nlgeom": "on"
    },
    "load": {
        "boundary_conditions": [
            {
                "type": "encastre",
                "region": "FixedFace",
                "name": "BC-Fixed"
            }
        ],
        "forces": [
            {
                "type": "concentrated",
                "value": 1000.0,
                "region": "LoadFace",
                "name": "ConcentratedForce-1"
            }
        ]
    },
    "mesh": {
        "element_type": "C3D8R",
        "size": 5.0
    },
    "job": {
        "name": "Job-Tension",
        "description": "Tension analysis of steel block"
    }
}
```

#### Example 2: Composite Plate (mm-t-s)
```json
{
    "general": {
        "unit_system": "mm-t-s",
        "cae_name": "CompositePlate",
        "model_name": "CompositePlate",
        "description": "Composite laminate plate under bending load"
    },
    "part": {
        "type": "shell",
        "geometry": "rectangular plate",
        "dimensions": {
            "length": 200.0,
            "width": 100.0,
            "thickness": 5.0
        }
    },
    "property": {
        "materials": [
            {
                "name": "CarbonFiber",
                "type": ["elastic_lamina", "density"],  // lamina + density
                "properties": {
                    "E1": 140000.0,
                    "E2": 10000.0,
                    "nu12": 0.3,
                    "G12": 5000.0,
                    "G13": 5000.0,
                    "G23": 3000.0,
                    "rho": 1.6e-9
                }
            }
        ],
        "section": {
            "type": "composite",
            "name": "CompositeSection",
            "layup": {
                "plies": [
                    {"name": "Ply1", "material": "CarbonFiber", "thickness": 1.0, "angle": 0.0},
                    {"name": "Ply2", "material": "CarbonFiber", "thickness": 1.0, "angle": 90.0},
                    {"name": "Ply3", "material": "CarbonFiber", "thickness": 1.0, "angle": 0.0}
                ]
            }
        },
        "assign": [
            {
                "part": "Plate",
                "section": "CompositeSection"
            }
        ]
    },
    "assembly": {
        "parts": ["Plate"],
        "instances": ["Plate-1"]
    },
    "step": {
        "type": "static",
        "name": "Step-1",
        "time_period": 1.0,
        "nlgeom": "off"
    },
    "load": {
        "pressures": [
            {
                "value": 0.1,
                "region": "TopFace",
                "name": "Pressure-1"
            }
        ]
    },
    "mesh": {
        "element_type": "S4R",
        "size": 10.0
    },
    "job": {
        "name": "Job-Plate",
        "description": "Composite plate bending analysis"
    }
}
```

## Important Notes

1. **Unit Consistency**: All physical quantities must use the selected unit system
2. **Geometry**: Provide clear description of shape and dimensions
3. **Material**: Include all required properties for selected material model
4. **Step**: Choose appropriate step type for analysis
5. **Load**: Specify type (force, pressure, displacement, etc.) and region
6. **Mesh**: Select element type based on part type and analysis

## Quick Checklist

- [ ] Select unit system (SI/mm-t-s/cm-g-s)
- [ ] Define part geometry and dimensions
- [ ] Specify material properties
- [ ] Define assembly structure
- [ ] Choose step type
- [ ] Apply boundary conditions and loads
- [ ] Set mesh parameters
- [ ] Configure job settings

## Output

Valid demand.json for ABAQUS simulation planning.

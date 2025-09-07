# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview
pdb2verse is a Python toolkit that converts PDB/mmCIF molecular structure files into UEFN Verse code for 3D visualization. The project consists of:

1. **Python exporter** (`pdb2verse.py`) - Converts molecular structures to Verse data files
2. **Verse devices** - UEFN/Fortnite Creative devices that spawn 3D molecular visualizations

## Core Architecture

### Data Flow
1. Input: PDB or mmCIF molecular structure files
2. Processing: RDKit parses structures, infers bonds using Hueckel method
3. Output: `molecule_data.verse` containing atom/bond data + two spawner devices

### File Structure
- `pdb2verse.py` - Main Python converter (uses RDKit + gemmi for mmCIF)
- `atom_spawner_device.verse` - Spawns spheres for atoms
- `bond_spawner_device.verse` - Spawns cylinders for chemical bonds  
- `molecule_data.verse` - Generated data file (atoms + bonds arrays)
- `requirements.txt` - Python dependencies (rdkit-pypi, gemmi)

### Key Technical Details
- **Units**: Input coordinates are in Ångströms, output in centimeters (configurable scale)
- **Bond inference**: Uses `rdDetermineBonds.DetermineBonds()` with Hueckel method
- **Coordinate system**: Verse uses +Z as cylinder long axis for bond alignment
- **Data structures**: Verse structs define atom (id, element, position, radius) and bond (atom indices, order)

## Development Commands

### Environment Setup

**Option 1: Conda (Recommended)**
```bash
conda env create -f environment.yml
conda activate pdb2verse
```

**Option 2: Virtualenv**
```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

### Running the Converter
```bash
# Basic usage
python pdb2verse.py input.pdb --name MoleculeName --scale 1.0 --output molecule_data.verse

# mmCIF input (auto-converts via gemmi)
python pdb2verse.py input.cif --name MoleculeName --scale 1.0 --output molecule_data.verse

# With bond limiting for large structures  
python pdb2verse.py input.pdb --max-bonds-per-atom 8 --scale 0.5
```

### Testing Changes
Test with small molecules first (e.g., 1crn.cif for crambin, ~600 atoms) before large structures.

## UEFN Integration
The generated files must be copied into a UEFN project's Verse directory. Two devices are required in the UEFN scene:
- `atom_spawner_device` (configure SphereAsset prop)  
- `bond_spawner_device` (configure CylinderAsset prop, ensure +Z is long axis)

## Dependencies
- **rdkit-pypi**: PDB parsing and bond inference
- **gemmi**: mmCIF to PDB conversion (optional, for .cif files)

No test framework is configured - validation is done by visual inspection in UEFN.
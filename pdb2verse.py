
#!/usr/bin/env python3
"""
pdb2verse.py — Convert a PDB/mmCIF structure into a Verse data file containing
atoms and bonds. Pair this with atom_spawner_device.verse and bond_spawner_device.verse.

Usage:
  python pdb2verse.py INPUT.(pdb|cif) --name Molecule --scale 1.0 --output molecule_data.verse

Notes:
  - RDKit parses PDB directly. For .cif, we convert via gemmi to a PDB block first.
  - Bonds are perceived with DetermineConnectivity + DetermineBonds (Hueckel).
  - Coordinates are assumed in Å; we write positions in centimeters using --scale (cm/Å).
"""
import argparse, os, sys
from typing import List, Tuple

# Optional mmCIF->PDB conversion
try:
    import gemmi  # pip install gemmi
    _HAS_GEMMI = True
except Exception:
    _HAS_GEMMI = False

from rdkit import Chem
from rdkit.Chem import rdDetermineBonds

# Minimal covalent radii (Å) for sizing spheres; extend as needed
COVALENT_RADII = {
    "H": 0.31, "C": 0.76, "N": 0.71, "O": 0.66, "F": 0.57,
    "P": 1.07, "S": 1.05, "Cl": 1.02, "Br": 1.20, "I": 1.39,
}

def cif_to_pdb_block(cif_path: str) -> str:
    if not _HAS_GEMMI:
        raise RuntimeError("Input is .cif but gemmi is not installed. `pip install gemmi` or pass a .pdb.")
    st = gemmi.read_structure(cif_path)
    # Optional: strip waters to lighten the scene (toggle as you like)
    # st.remove_waters()
    for mdl in st:
        return mdl.as_pdb_string()
    raise RuntimeError("No model found in CIF.")

def load_mol(path: str) -> Chem.Mol:
    if path.lower().endswith(".cif"):
        pdb_block = cif_to_pdb_block(path)
        mol = Chem.MolFromPDBBlock(pdb_block, removeHs=False, sanitize=False)
    else:
        mol = Chem.MolFromPDBFile(path, removeHs=False, sanitize=False)
    if mol is None:
        raise RuntimeError("Failed to parse structure.")
    
    rdDetermineBonds.DetermineConnectivity(mol)
    
    try:
        rdDetermineBonds.DetermineBonds(mol, useHueckel=True, allowChargedFragments=True)
        Chem.SanitizeMol(mol)
    except Exception as e:
        print(f"Warning: Bond determination failed ({e}), trying without charge matching...")
        try:
            rdDetermineBonds.DetermineBonds(mol, useHueckel=False, allowChargedFragments=True)
            Chem.SanitizeMol(mol)
        except Exception as e2:
            print(f"Warning: Still failed ({e2}), proceeding with connectivity-only bonds...")
            try:
                Chem.SanitizeMol(mol, sanitizeOps=Chem.SanitizeFlags.SANITIZE_ALL ^ Chem.SanitizeFlags.SANITIZE_VALENCES)
            except Exception:
                pass
    
    return mol

def extract_atoms_bonds(mol: Chem.Mol, cm_per_A: float, max_bonds_per_atom: int):
    conf = mol.GetConformer()
    atoms = []
    for idx, atom in enumerate(mol.GetAtoms()):
        p = conf.GetAtomPosition(idx)
        el = atom.GetSymbol()
        atoms.append({
            "id": idx,
            "el": el,
            "x": p.x * cm_per_A,
            "y": p.y * cm_per_A,
            "z": p.z * cm_per_A,
            "rad": COVALENT_RADII.get(el, 0.75) * cm_per_A,  # cm after scale
        })

    bonds = []
    for b in mol.GetBonds():
        a = b.GetBeginAtomIdx()
        c = b.GetEndAtomIdx()
        order = int(round(b.GetBondTypeAsDouble()))
        if order < 1: order = 1
        if order > 3: order = 3
        bonds.append({"a": a, "b": c, "order": order})

    if max_bonds_per_atom > 0:
        deg = {i: 0 for i in range(len(atoms))}
        filtered = []
        for bd in sorted(bonds, key=lambda d: d["order"], reverse=True):
            if deg[bd["a"]] < max_bonds_per_atom and deg[bd["b"]] < max_bonds_per_atom:
                filtered.append(bd)
                deg[bd["a"]] += 1
                deg[bd["b"]] += 1
        bonds = filtered

    return atoms, bonds

def verse_escape(name: str) -> str:
    base = "".join(ch if ch.isalnum() else "_" for ch in name)
    if base and base[0].isdigit():
        base = "_" + base
    return base

def write_molecule_data_verse(path: str, name: str, atoms: List[dict], bonds: List[dict]):
    vname = verse_escape(name)

    atom_rows = []
    for a in atoms:
        atom_rows.append(f'    (id:{a["id"]}, el:"{a["el"]}", pos:({a["x"]:.4f}, {a["y"]:.4f}, {a["z"]:.4f}), rad:{a["rad"]:.4f})')

    bond_rows = []
    for b in bonds:
        bond_rows.append(f'    (a:{b["a"]}, b:{b["b"]}, order:{b["order"]})')

    atoms_joined = ',\n'.join(atom_rows)
    bonds_joined = ',\n'.join(bond_rows)

    verse = f"""using {{ /UnrealEngine.com/Temporary/SpatialMath }}

# Auto-generated data for {name}
# Units: centimeters (export scale applied prior to writing)

atom := struct:
    id: int
    el: string
    pos: vector3
    rad: float

bond := struct:
    a: int
    b: int
    order: int

ATOMS : []atom = array:
{atoms_joined}
;

BONDS : []bond = array:
{bonds_joined}
;

# Shared helpers so devices don't have to re-declare them

get_atom_pos(id:int, Out:vector3):logic=
    for A:atom in ATOMS:
        if (A.id = id):
            Out := A.pos
            return true
    return false

distance(a:vector3, b:vector3):float = Length(b - a)

rotation_from_to(from:vector3, to:vector3):rotation =
    dotv := Dot(from, to)
    if (dotv > 0.999):
        return rotation{{}}
    if (dotv < -0.999):
        axis := Normalize(Cross(from, vector3{{{{1.0,0.0,0.0}}}}))
        if (Length(axis) < 1e-6):
            axis := Normalize(Cross(from, vector3{{{{0.0,1.0,0.0}}}}))
        return MakeRotationFromAxisAngle(axis, 180.0)
    axis := Normalize(Cross(from, to))
    angle_deg := Acos(dotv) * 180.0 / 3.1415926535
    return MakeRotationFromAxisAngle(axis, angle_deg)
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(verse)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", help="Path to .pdb or .cif")
    ap.add_argument("--name", default="Molecule", help="Logical name (for comments only; data symbols are generic)")
    ap.add_argument("--scale", type=float, default=1.0, help="Centimeters per Ångström (default 1.0)")
    ap.add_argument("--output", default="molecule_data.verse", help="Output Verse data file")
    ap.add_argument("--max-bonds-per-atom", type=int, default=12, help="Sanity clamp (0 disables)")
    args = ap.parse_args()

    if not os.path.exists(args.input):
        print(f"Input not found: {args.input}", file=sys.stderr)
        sys.exit(2)

    try:
        mol = load_mol(args.input)
        atoms, bonds = extract_atoms_bonds(mol, args.scale, args.max_bonds_per_atom)
        write_molecule_data_verse(args.output, args.name, atoms, bonds)
        print(f"Wrote {args.output} (atoms={len(atoms)}, bonds={len(bonds)})")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()

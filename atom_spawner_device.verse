
using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }
using { /UnrealEngine.com/Temporary/SpatialMath }

# Pulls in ATOMS from the generated data file.
# Ensure `molecule_data.verse` is present in the same Verse module.
# (Struct definitions and ATOMS array live in that file.)

atom_spawner_device := class(creative_device):

    @editable
    SphereAsset : creative_prop_asset = DefaultCreativePropAsset

    @editable
    AtomScale : float = 1.0      # multiplies atom radius

    Spawned : []creative_prop = array{}

    OnBegin<override>()<suspends>:void =
        Print("Spawning atoms…")
        spawn SpawnAtoms()

    SpawnAtoms()<suspends>:void =
        for A:atom in ATOMS:
            S := SpawnProp(
                SphereAsset,
                translation := A.pos,
                scale := vector3{A.rad * AtomScale, A.rad * AtomScale, A.rad * AtomScale}
            )
            Spawned.Add(S)

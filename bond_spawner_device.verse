
using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }
using { /UnrealEngine.com/Temporary/SpatialMath }

# Pulls in ATOMS/BONDS and helpers from the generated data file.

bond_spawner_device := class(creative_device):

    @editable
    CylinderAsset : creative_prop_asset = DefaultCreativePropAsset

    @editable
    BaseBondRadius : float = 8.0   # cm
    @editable
    OrderScaleStep : float = 0.85  # per extra order (1->1.0, 2->1.85, 3->2.70)

    Spawned : []creative_prop = array{}

    OnBegin<override>()<suspends>:void =
        Print("Spawning bonds…")
        spawn SpawnBonds()

    SpawnBonds()<suspends>:void =
        up := vector3{0.0,0.0,1.0}
        for B:bond in BONDS:
            if (get_atom_pos(B.a, APos := vector3{0.0,0.0,0.0}) and get_atom_pos(B.b, BPos := vector3{0.0,0.0,0.0})):
                dir := Normalize(BPos - APos)
                L := distance(APos, BPos)
                mid := (APos + BPos) / 2.0
                rot := rotation_from_to(up, dir)

                order_scale := 1.0 + (OrderScaleStep * float[B.order - 1])
                r := BaseBondRadius * order_scale

                C := SpawnProp(
                    CylinderAsset,
                    translation := mid,
                    rotation := rot,
                    scale := vector3{r, r, L / 2.0}
                )
                Spawned.Add(C)

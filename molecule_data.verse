
using { /UnrealEngine.com/Temporary/SpatialMath }

# Auto-generated data for Demo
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
    (id:0, el:"C", pos:(0.0, 0.0, 0.0),   rad:30.0),
    (id:1, el:"O", pos:(150.0, 0.0, 0.0), rad:32.0),
    (id:2, el:"N", pos:(0.0, 150.0, 0.0), rad:31.0)
;

BONDS : []bond = array:
    (a:0, b:1, order:2),
    (a:0, b:2, order:1)
;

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
        return rotation{}
    if (dotv < -0.999):
        axis := Normalize(Cross(from, vector3{1.0,0.0,0.0}))
        if (Length(axis) < 1e-6):
            axis := Normalize(Cross(from, vector3{0.0,1.0,0.0}))
        return MakeRotationFromAxisAngle(axis, 180.0)
    axis := Normalize(Cross(from, to))
    angle_deg := Acos(dotv) * 180.0 / 3.1415926535
    return MakeRotationFromAxisAngle(axis, angle_deg)

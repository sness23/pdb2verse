using { /UnrealEngine.com/Temporary/SpatialMath }

# Auto-generated data for erm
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
    (id:0, el:"N", pos:(32.9800, 9.9690, 23.8340), rad:0.7100),
    (id:1, el:"C", pos:(33.4190, 8.5930, 24.1170), rad:0.7600),
    (id:2, el:"C", pos:(33.7010, 8.5020, 25.6010), rad:0.7600),
    (id:3, el:"O", pos:(34.2870, 9.4130, 26.1610), rad:0.6600),
    (id:4, el:"C", pos:(34.6960, 8.3530, 23.3780), rad:0.7600),
    (id:5, el:"C", pos:(35.1170, 6.9210, 23.3370), rad:0.7600),
    (id:6, el:"N", pos:(35.6130, 6.2540, 24.4420), rad:0.7100),
    (id:7, el:"C", pos:(35.2000, 6.0510, 22.3020), rad:0.7600),
    (id:8, el:"C", pos:(35.8900, 5.0070, 24.1040), rad:0.7600),
    (id:9, el:"N", pos:(35.6740, 4.8650, 22.8050), rad:0.7100)
;

BONDS : []bond = array:
    (a:1, b:0, order:1),
    (a:2, b:1, order:1),
    (a:3, b:2, order:1),
    (a:4, b:1, order:1),
    (a:5, b:4, order:1),
    (a:6, b:5, order:1),
    (a:7, b:5, order:1),
    (a:8, b:6, order:1),
    (a:9, b:8, order:1),
    (a:9, b:7, order:1)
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
        return rotation{}
    if (dotv < -0.999):
        axis := Normalize(Cross(from, vector3{{1.0,0.0,0.0}}))
        if (Length(axis) < 1e-6):
            axis := Normalize(Cross(from, vector3{{0.0,1.0,0.0}}))
        return MakeRotationFromAxisAngle(axis, 180.0)
    axis := Normalize(Cross(from, to))
    angle_deg := Acos(dotv) * 180.0 / 3.1415926535
    return MakeRotationFromAxisAngle(axis, angle_deg)

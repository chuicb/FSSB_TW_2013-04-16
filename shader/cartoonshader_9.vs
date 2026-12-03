vs.1.0
dcl_position v0
dcl_normal v3
dcl_texcoord0 v7

m4x4 oPos, v0, c0
m3x3 r0, v3, c5
mov oT0.xy, v7
dp3 oT1.x, r0, c4
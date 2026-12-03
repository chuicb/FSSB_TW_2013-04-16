vs.1.0
dcl_position v0
dcl_normal v1
dcl_texcoord0 v2

m4x4 oPos, v0, c0
mov oT0.xy, v2

m3x3 r0, v1, c5
m4x3 r1.xyz, v0 , c5

dp3 oT1.x, r0, c4
mov oT2.xyz, r0
add oT3.xyz , c8 , -r1


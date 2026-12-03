vs.1.0

dcl_position v0
dcl_normal v3
;	dcl_texcoord0 v7

m4x4 r0, v0, c0
m3x4 r1, v3, c0

rsq r2.x, r0.z
rcp r2.x, r2.x

mul r1, r1, r2.x
mul r1, r1, c9.x

add oPos, r0, r1
mov oPos.z, r0.z
mov oPos.w, r0.w

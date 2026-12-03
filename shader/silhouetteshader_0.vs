vs.1.1

def c9, 3, 1 , 0.003f , 0

dcl_position v0
dcl_normal v1
dcl_texcoord0 v2

dcl_texcoord1 v3
dcl_texcoord2 v4

dcl_texcoord3 v5
dcl_texcoord4 v6

m4x4 r0, v0, c0
m3x4 r1, v1, c0

rsq r2.x, r0.z
rcp r2.x, r2.x

mul r1, r1, r2.x
mul r1, r1, c9.z

add oPos, r0, r1
mov oPos.z, r0.z
mov oPos.w, r0.w
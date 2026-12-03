vs_1_1

def c9, 3, 1 , 0 , 0

dcl_position v0
dcl_normal v1
dcl_texcoord0 v2

dcl_texcoord1 v3
dcl_texcoord2 v4

dcl_texcoord3 v5
dcl_texcoord4 v6

//mov v0.w, c9.y
m4x4 oPos, v0, c0
mov oT0.xy , v2.xy
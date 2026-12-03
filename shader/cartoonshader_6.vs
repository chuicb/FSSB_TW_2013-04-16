vs_2_0

def c9, 3, 1 , 0 , 0

dcl_position v0
dcl_normal v1
dcl_texcoord0 v2

dcl_texcoord1 v3
dcl_texcoord2 v4

dcl_texcoord3 v5
dcl_texcoord4 v6

mul r0, v5.xyzw, c9.xxxx

//Set 1
mova a0.x, r0.x
m4x3 r1.xyz,v0,c[a0.x + 10]
m3x3 r2.xyz,v1,c[a0.x + 10]
//blend them
mul r3.xyz,r1.xyz,v3.xxx
mul r4.xyz,r2.xyz,v3.xxx

//Set 2
mova a0.x, r0.y
m4x3 r1.xyz,v0,c[a0.x + 10]
m3x3 r2.xyz,v1,c[a0.x + 10]
//blend them
mad r3.xyz,r1.xyz,v3.yyy , r3.xyz
mad r4.xyz,r2.xyz,v3.yyy , r4.xyz

//Set 3
mova a0.x, r0.z
m4x3 r1.xyz,v0,c[a0.x + 10]
m3x3 r2.xyz,v1,c[a0.x + 10]
//blend them
mad r3.xyz,r1.xyz,v3.zzz , r3.xyz
mad r4.xyz,r2.xyz,v3.zzz , r4.xyz

//Set 4
mova a0.x, r0.w
m4x3 r1.xyz,v0,c[a0.x + 10]
m3x3 r2.xyz,v1,c[a0.x + 10]
//blend them
mad r3.xyz,r1.xyz,v3.www , r3.xyz
mad r4.xyz,r2.xyz,v3.www , r4.xyz

mul r0, v6.xy, c9.xx

//Set 5
mova a0.x, r0.x
m4x3 r1.xyz,v0,c[a0.x + 10]
m3x3 r2.xyz,v1,c[a0.x + 10]
//blend them
mad r3.xyz,r1.xyz,v4.xxx , r3.xyz
mad r4.xyz,r2.xyz,v4.xxx , r4.xyz

//Set 6
mova a0.x, r0.y
m4x3 r1.xyz,v0,c[a0.x + 10]
m3x3 r2.xyz,v1,c[a0.x + 10]
//blend them
mad r3.xyz,r1.xyz,v4.yyy , r3.xyz
mad r4.xyz,r2.xyz,v4.yyy , r4.xyz

mov r3.w, c9.y
m4x4 oPos, r3, c0

m4x3 r1.xyz, r3, c5
m3x3 r2.xyz, r4, c5

mov oT0.xy , v2
dp3 oT1.x, r2, c4
mov oT2.xyz, r2
add oT3.xyz , c8 , -r1
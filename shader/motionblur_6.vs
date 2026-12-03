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
m4x3 r1.xyz,v0,c[a0.x + 15]
m3x3 r2.xyz,v1,c[a0.x + 15]
//blend them
mul r3.xyz,r1.xyz,v3.xxx
mul r4.xyz,r2.xyz,v3.xxx

//Set 2
mova a0.x, r0.y
m4x3 r1.xyz,v0,c[a0.x + 15]
m3x3 r2.xyz,v1,c[a0.x + 15]
//blend them
mad r3.xyz,r1.xyz,v3.yyy , r3.xyz
mad r4.xyz,r2.xyz,v3.yyy , r4.xyz

//Set 3
mova a0.x, r0.z
m4x3 r1.xyz,v0,c[a0.x + 15]
m3x3 r2.xyz,v1,c[a0.x + 15]
//blend them
mad r3.xyz,r1.xyz,v3.zzz , r3.xyz
mad r4.xyz,r2.xyz,v3.zzz , r4.xyz

//Set 4
mova a0.x, r0.w
m4x3 r1.xyz,v0,c[a0.x + 15]
m3x3 r2.xyz,v1,c[a0.x + 15]
//blend them
mad r3.xyz,r1.xyz,v3.www , r3.xyz
mad r4.xyz,r2.xyz,v3.www , r4.xyz

mul r0, v6.xy, c9.xx

//Set 5
mova a0.x, r0.x
m4x3 r1.xyz,v0,c[a0.x + 15]
m3x3 r2.xyz,v1,c[a0.x + 15]
//blend them
mad r3.xyz,r1.xyz,v4.xxx , r3.xyz
mad r4.xyz,r2.xyz,v4.xxx , r4.xyz

//Set 6
mova a0.x, r0.y
m4x3 r1.xyz,v0,c[a0.x + 15]
m3x3 r2.xyz,v1,c[a0.x + 15]
//blend them
mad r3.xyz,r1.xyz,v4.yyy , r3.xyz
mad r4.xyz,r2.xyz,v4.yyy , r4.xyz

mov r3.w, c9.y

// calculate direction vector
m4x4 r0, r3, c0
m4x4 r1, r3, c4
m3x3 r2.xyz, r4.xyz, c4
sub r5, r0, r1

// check distance and motion blur range
dp3 r6.x, r5.xyz, r5.xyz
slt r6.y, c10.y, r6.x
mul r6.y, c10.x, r6.y

// normalize direction vector
//rsq r6.x, r6.x
//rcp r6.x, r6.x
//mul r5, r5, r6.x

// check normal vector and direction vector have same direction
dp3 r6.z, r2, r5
slt r6.z, r6.z, c10.z
mul r6.z, r6.z, r6.y 
mul r6.z, r6.z, c10.w 

// set position
mad oPos, -r5, r6.z, r0

// set alpha value
dp3 r6.z, r2.xyz, r5.xyz
sge oD0.w, r6.z, c10.z

// cartoon rendering
m3x3 r0.xyz, r4, c11
mov oT0.xy, v2.xy
dp3 oT1.x, r0.xyz, c8.xyz
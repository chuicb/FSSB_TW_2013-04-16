vs.1.0
dcl_position v0
dcl_normal v3
dcl_texcoord0 v7

// calculate direction vector
m4x4 r0, v0, c0
m4x4 r1, v0, c4
m3x3 r2, v3, c4
sub r3, r0, r1

// check distance and motion blur range
dp3 r4.x, r3.xyz, r3.xyz
slt r4.y, c22.y, r4.x
mul r4.y, c22.x, r4.y

// normalize direction vector
//rsq r4.x, r4.x
//rcp r4.x, r4.x
//mul r3, r3, r4.x

// check normal vector and direction vector have same direction
dp3 r4.z, r2, r3
slt r4.z, r4.z, c22.z
mul r4.z, r4.z, r4.y 
mul r4.z, r4.z, c22.w 

// set position
mad oPos, -r3, r4.z, r0

// set alpha value
dp3 r4.z, r2, r3
sge oD0.w, r4.z, c22.z

// cartoon rendering
m3x3 r0, v3, c8
mov oT0.xy, v7
dp3 oT1.x, r0, c21
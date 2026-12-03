-------------------------
-- GENERAL CONST
-------------------------

--|--------------------Z축--------------------|
--|		:		:		|
--|		:		:		|	<- 게임 플레이 코트 업뷰
--|		:		:		|
--|		:		:		|
--|		:		:		X축
--<------------> <--------------> <-------------->
--		|-------| 
Z_MiddleBorder = 3.		-- 코트를 3 영역으로 나누기 위해 사용된 변수
X_Rim = 12				-- 림의 x축 위치
-- 게임 플레이 영역(코트 위치좌표)
X_ForeBound = 2.0
X_BackBound = 11.0
Z_LeftBound = -6.5
Z_RightBound = 6.5
--//
DIST_Mark = 0.5			-- 내가 마크할 캐릭터로부터 떨어진 Z축 거리
DIST_Evade = 2.0		-- 충돌할 가능성이 있다고 판단되는 최대 거리 			-- bhcho 070511 : 회피 각도 조정
DIST_Evade1 = 1.0
DIST_FaceUp = 1.		-- 페이스업 하기위해 사용되는 나와 마크할 캐릭터의 최대 거리			-- remark : in agent profile ??
DIST_BallToCatch = 1.0														-- 070515 fabien... in agent profile ????
DIST_MoveMark = 1.0		-- 마크하기위해 움직이는 상대캐릭터와 나와의 최대 거리		-- bhcho 070510
DIST_MinMove = 0.001		-- 캐릭터가 움직이기 위한 최소 위치 이동값				-- bhcho 070514
Y_ShootBall = 1.7		-- 공이 언제 슛중인지 확인하기 위해 사용되는 공의 Y위치
ANGLE_Evade = 90. 		-- 다른 캐릭터와 충돌할 가능성이 있을때 회전할 각도			-- bhcho 070511 : 회피 각도 조정
-- 일반각과 호도법 표기 변경을 위한 변수
ANGLE_Total = 180.
PI = 3.141592
--//

-- 070511 돌파와 박스 아웃 추가
DIST_ToRimMaxBoxOut = 7.0
DIST_ToRimMinBoxOut = 2.
DIST_BoxOut = 1.0
-- //

FSM_NO = 0
FSM_PLAY_ATTACK = 1     -- 볼을 가진 공격수 
FSM_PLAY_OFFENCE = 2    -- 볼을 가지지 않은 공격수 
FSM_PLAY_DEFENCE = 3    -- 수비수 

-- 070515 fabien
-- 공 상태 (In:GetBallState() 리턴 값)
BALLSTATE_NONE = 0
BALLSTATE_USER = 1
BALLSTATE_LOSE = 2
BALLSTATE_SHOOT = 3
BALLSTATE_PASS = 4
-- 070515 fabien end

TIME_ViolShoot = 4		-- 070517 fabien TEST

count_HasNotMoved = 0		-- 070517 fabien
COUNT_HasNotMovedToPass = 6	-- 070517 fabien TEST

COUNT_WaitNextDir = 15



ClearSpot = {
-- red
	SVector(11.0,0.0,6.5),
	SVector(11.0,0.0,-6.5),
	SVector(8.0,0.0,6.0),	
	SVector(8.0,0.0,-6.0),
	SVector(5.8,0.0,4.6),
	SVector(5.8,0.0,-4.6),
	SVector(4.1,0.0,2.8),
	SVector(4.1,0.0,-2.8),
	SVector(3.4,0.0,0.0)
-- red end
}



----------------------
-- KEYCODE CONST
----------------------
GF_KEYCODE_NONE = 0
	
GF_KEYCODE_ENTER = 1
GF_KEYCODE_ESCAPE = 2

GF_KEYCODE_UP = 3
GF_KEYCODE_DOWN = 4
GF_KEYCODE_LEFT = 5
GF_KEYCODE_RIGHT = 6

GF_KEYCODE_DIR_7 = 7 -- North west.
GF_KEYCODE_DIR_9 = 8 -- North east.
GF_KEYCODE_DIR_1 = 9 -- South west.
GF_KEYCODE_DIR_3 = 10 -- South east.

GF_KEYCODE_A = 11
GF_KEYCODE_S = 12
GF_KEYCODE_D = 13
GF_KEYCODE_W = 14
GF_KEYCODE_E = 15
GF_KEYCODE_Q = 16
-- 070529 fabien Korea key addition
GF_KEYCODE_Z =17
GF_KEYCODE_C = 18
GF_KEYCODE_F = 19

GF_KEYCODE_D_ = 20
GF_KEYCODE_D_D = 21
GF_KEYCODE_D_D_D = 22

GF_KEYCODE_D_A = 23
GF_KEYCODE_S_D = 24
GF_KEYCODE_D_S = 25
GF_KEYCODE_D_Q = 26
GF_KEYCODE_D_E = 27
GF_KEYCODE_D_Z = 28
GF_KEYCODE_D_C = 29
GF_KEYCODE_S_S = 30
GF_KEYCODE_D_F = 31

GF_KEYCODE_1 = 32
GF_KEYCODE_2 = 33
GF_KEYCODE_3 = 34
GF_KEYCODE_4 = 35
GF_KEYCODE_5 = 36
GF_KEYCODE_6 = 37
GF_KEYCODE_7 = 38
GF_KEYCODE_8 = 39
GF_KEYCODE_9 = 40
GF_KEYCODE_0 = 41

GF_KEYCODE_SPACE = 42

GF_KEYCODE_LSHIFT = 43
GF_KEYCODE_RSHIFT = 44
GF_KEYCODE_LCONTROL = 45

GF_KEYCODE_R = 46

GF_KEYCODE_COUNT = 47
-- 070828 fabien jpn end

CENTER  = 0

SHOOTING_GUARD = 6
POINT_GUARD = 5
GUARD   = 2

FORWARD = 1
POWR_FORWARD = 3
SMAL_FORWARD = 4

-- 070515 fabien
vLastLoc = {x=0,z=0}		
DIST_EffectiveMove = 0.02


-- 기본 AI 함수
--dofile("dreamAI/Script/system_functions.lua")	



-----------------------------------------------------------------------------
--END_OF_HEADER. DO NOT DELETE THIS LINE. STATES DEFINITION BEGINS HERE --

STATE_Start = 0
STATE_Attack = 1
STATE_AttackStart = 2
STATE_StandA = 3
STATE_MoveA = 4
STATE_Shoot = 5
STATE_NoBall = 6
STATE_NoBallStart = 7
STATE_Defence = 8
STATE_DefenceStart = 9
STATE_Block = 10
STATE_StealIn = 11
STATE_DefenceMove = 12
STATE_DefenceMoveStart = 13
STATE_StandD = 14
STATE_MoveD = 15
STATE_Common = 16
STATE_CommonStart = 17
STATE_Catch = 18
STATE_Rebound = 19
STATE_MoveC = 20
STATE_PassOut = 21
STATE_Offence = 22
STATE_OffenceStart = 23
STATE_MoveO = 24
STATE_StandO = 25

-- 070425 fabien
STATE_table =
{
	"start",	
	"attack",
	"attStart",
	"standA",
	"moveA",
	"shoot",
	"noBall",
	"noBStart",
	"defence",
	"defStart",
	"block",
	"stealIn",
	"defMove",
	"defMStart",
	"standD",
	"moveD",
	"common",
	"comStart",
	"catch",
	"rebound",
	"moveC",
	"passOut",
	"offence",
	"offStart",
	"moveO",
	"standO"	
}
-- 070425 end


-- 070611 bhcho 캐럭터
STATE_NONE = 0
STATE_STAND = 1
STATE_MOVE = 2
STATE_HANDCHANGE = 3
STATE_COLLISION = 4
STATE_TURN = 5
STATE_ROTATE = 6
STATE_PASSIN = 7
STATE_PASSIN2 = 8
STATE_PASSOUT = 9
STATE_PASSOUT2 = 10
STATE_SHOOT = 11
STATE_SHOOT2 = 12
STATE_SHOOTCLUTCH = 13
STATE_DRSHOOT = 14
STATE_GOSHOOT = 15
STATE_REBOUND = 16
STATE_TIPOUT = 17
STATE_TIPIN = 18
STATE_BLOCK = 19
STATE_BLOCKOUT = 20
STATE_STEALIN = 21
STATE_STEALOUT = 22
STATE_CATCH = 23
STATE_ALLYOOP = 24
STATE_DRIVEIN = 25
STATE_CHECK = 26
STATE_CROSSOVER = 27
STATE_SCREEN = 28
STATE_FACEUP = 29
STATE_BOXOUT = 30
STATE_BACKDOWN = 31
STATE_PASSREQ = 32
STATE_PIVOT = 33
STATE_DOWN = 34
STATE_SHOOTAFTER = 35
STATE_GOALINAFTER = 36
STATE_VICTORY = 37
STATE_LOSE = 38
STATE_DASHDRIBBLE = 39
STATE_RUNTOGETBALL = 40
INPUT_SIGNAL = 41
STATE_MAX = 42

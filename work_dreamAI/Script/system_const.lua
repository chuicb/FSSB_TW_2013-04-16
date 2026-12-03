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
DIST_Mark = 0.5			-- 내가 마크할 캐릭터로부터 떨어진 Z축 거리 -- bhcho 070620
DIST_MaxMark = 0.6			-- bhcho 070620
DIST_Evade = 1.3		-- 충돌할 가능성이 있다고 판단되는 최대 거리 			-- bhcho 070614 : 회피 거리 조정
DIST_FaceUp = 1.		-- 페이스업 하기위해 사용되는 나와 마크할 캐릭터의 최대 거리			-- remark : in agent profile ??
DIST_BallToCatch = 1.0														-- 070515 fabien... in agent profile ????
DIST_MoveMark = 0.5		-- 마크하기위해 움직이는 상대캐릭터와 나와의 최대 거리		-- bhcho 070510
DIST_MinMove = 0.4		-- 캐릭터가 움직이기 위한 최소 위치 이동값				-- bhcho 070514
DIST_BreakThrough = 1.5 -- bhcho 070612
DIST_MaxRebound = 2.5 -- bhcho 070612
DIST_ShootMarkAgent = 0.7 -- bhcho 070613
DIST_BackDown = 1.0 -- bhcho 070614
DIST_DivingMin = 0.3 -- bhcho 070618
DIST_DivingMax = 0.6 -- bhcho 070618
Y_DivingMax = 2.5
Y_DivingMin = 0.1
DIST_3Point = 7.2
DIST_Disturb = 1.0
DIST_Steal = 1.0
DIST_MaxShoot_C = 3.0
DIST_MinShoot_F = 3.0
DIST_MaxShoot_F = 7.0
DIST_MinShoot_G = 4.0
DIST_MaxShoot_G = 7.5
Y_ShootBall = 1.7		-- 공이 언제 슛중인지 확인하기 위해 사용되는 공의 Y위치
ANGLE_Evade = 30. 		-- 다른 캐릭터와 충돌할 가능성이 있을때 회전할 각도			-- bhcho 070614 : 회피 각도 조정
-- 일반각과 호도법 표기 변경을 위한 변수
ANGLE_Total = 180.
PI = 3.141592
--//

-- 070511 돌파와 박스 아웃 추가
DIST_ToRimMaxBoxOut = 7.0
DIST_ToRimMinBoxOut = 2.
DIST_BoxOut = 1.0
DIST_Block = 2.0 -- bhcho 070615
DIST_LayUp = 2.425 -- bhcho 070621
DIST_ChangeMark = 1.0
-- //

-- 070515 fabien
-- 공 상태 (In:GetBallState() 리턴 값)
BALLSTATE_NONE = 0
BALLSTATE_USER = 1
BALLSTATE_LOSE = 2
BALLSTATE_SHOOT = 3
BALLSTATE_PASS = 4
-- 070515 fabien end

TIME_ViolShoot = 4		-- 070517 fabien TEST

TIME_FaceUp = 15 -- 30
TIME_Disturb = 5 -- 10
TIME_Fake = 7 -- 15
TIME_BackDown =  30 -- 60
TIME_NoOutput =  30 -- 60
TIME_WarmUp = 75 -- 150
TIME_StandToShoot =  3 -- 5
TIME_Turn =  15 -- 5

MAX_Prob = 10 -- 070612 bhcho

count_HasNotMoved = 0		-- 070517 fabien
COUNT_HasNotMovedToPass = 6	-- 070517 fabien TEST

PROB_TipIn = 0.5 -- bhcho 070625 TipIn 확률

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

-- 070620 sonam
SKILL_SHOOTFAKE		=	1	-- 공을가진 직접공격수가 D버튼을 살짝 누름(슛페이크)
SKILL_FADEAWAY2     =   2	--공을가진 직접공격수가 미들슛 지역에서 골대 반대방향으로 키를 누르고 D를 누름
SKILL_FADEAWAY3     =   4	--공을가진 직접공격수가 3점슛 지역에서 골대 반대방향으로 키를 누르고 D를 누름
SKILL_HOOKSHOOT     =   8	--공을가진 직접공격수가 골밑슛 지역에서 골대 반대방향으로 키를 누르고 D를 누름   
SKILL_DBCLUTCH      =   16	--공을가진 직접공격수가 드라이브인 지역이나 골밑 지역에서 골대 방향으로 키를 누르고 D,D를 누름    
SKILL_ALLYOOPJUMP   =   32	--포인트가드가 F버튼으로 앨리웁을 던져주면 공을 잡기 위해 점프를 하는 동작(가드가 F눌러 공을 올리면 강제로 점프를 함)
SKILL_SHOOTMARK     =   64	--공격자 앞에서 손을들어 마크하는 기술 (수비시 A키)
SKILL_BLOCKCATCH    =   128	--슛을 블락할때 공을 처내는게 아닌 공을 공중에서 잡아버리는 기술(수비시D,D)
SKILL_DIVECATCH     =   256	--루즈볼을 잡기 위해 다이빙캐치를 하는 모션.(공 루즈볼시 S)
SKILL_TIPOUT        =   512	--리바운드 시도시 공을 잡는게 아니라 공을 위로 쳐내는 모션.(리바운드시 A버튼)
SKILL_TIPIN         =   1024	--리바운드 시도시 공을 림으로 다시 밀어 넣는 모션(리바운드시 D)
SKILL_TIPDUNK       =   2048	--팁인 시도시 확률로 발동. 팁인이 아닌 공을 공중에서 잡고 덩크를 시도(리바운드시 D)
--SKILL_NONSTOPPASS   =   4096	--
SKILL_SHOOTPASS     =   8192	--직접 공격수가 골대 방향으로 화살표를 누르고 D,S를 연속적으로 누르면 슛모션중에 패스를 함.(공격시 방향키+D,S)
SKILL_ALLYOOPPASS   =   16384	--직접 공격수가 앨리웁 패스를 골대방향으로 던져준다. (공격시 F버튼)
SKILL_HOOKUPPASS    =   32768	--직접 공격수가 골밑지역에서 골대 방향으로 화살표를 누르고 D,F를 연속적으로 누르면 슛모션중에 앨리웁 패스를 준다..(공격시 방향키+D,F)
SKILL_SCREEN        =   65536	--간접 공격수가 충돌하는 수비수를 밀어내는 동장(공을 가지고 있지 않은 공격수 W)      
SKILL_FACEUP        =   131072	--수비수가 드리블을 막기 위해 하는 동작(수비시 W)
SKILL_BOXOUT        =   262144	--리바운드시 뒤에 있는 캐릭터가 공을 잡지 못하게 등으로 막는 기술(공이 루즈볼시 W)
SKILL_THROWPASS     =   524288	--패스를 받는 사람이 달리는 중에서도 패스를 받을 수 있도록 함 (S키를 누를때 패스 받는사람으로 확인)
--SKILL_RESERVED0     =   1048576	--
--SKILL_RESERVED1     =   2097152	--
--SKILL_RESERVED2     =   4194304	--
--SKILL_RESERVED3     =   8388608	--
SKILL_DIRECTPASS    =   16777216	--직접공격수가 Q, E로 원하는 캐릭터에게 패스해주는 기술
SKILL_BACKDRIBBLE   =   33554432	--직접공격수가 골대 반대 방향으로 드리블을 하는 기술(골대 반대방향 방향키+A)
--SKILL_DFAKEDRIBBLE  =   67108864	--
SKILL_HOOKUP        =   134217728	--공중에서 공받아 덩크할 수 있게 패스하는 기술(포인트 가드만 가질 수 있는 기술 F키로 발동)
--SKILL_ANYDUNK       =   268435456	--
--SKILL_DFAKEPOWER    =   536870912	--
--SKILL_FAKEPOWERRAN  =   1073741824	--
--SKILL_DREAMSHAKE    =   2147483648	--
-- 070620 end

-- 070618 bhcho

Marker = {home = {1,2,3}, away = {1,2,3}}

MarkTable_3on3 = {}
MarkTable_3on3[  0] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[  1] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[  2] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[  3] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[  4] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[  5] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[  6] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[  7] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[  8] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[  9] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[ 10] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[ 11] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[ 12] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[ 13] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[ 14] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[ 15] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[ 16] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[ 17] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[ 18] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[ 19] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[ 20] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[ 21] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[ 22] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[ 23] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[ 24] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[ 25] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[ 26] = {1,2,3} -- 수비수  Center,  Center,  Center
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[ 27] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[ 28] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[ 29] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[ 30] = {1,3,2} -- 수비수  Center,  Center, Forward
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[ 31] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[ 32] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[ 33] = {1,3,2} -- 수비수  Center,  Center, Forward
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[ 34] = {1,3,2} -- 수비수  Center,  Center, Forward
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[ 35] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[ 36] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[ 37] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[ 38] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[ 39] = {1,3,2} -- 수비수  Center,  Center, Forward
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[ 40] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[ 41] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[ 42] = {1,3,2} -- 수비수  Center,  Center, Forward
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[ 43] = {1,3,2} -- 수비수  Center,  Center, Forward
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[ 44] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[ 45] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[ 46] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[ 47] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[ 48] = {1,3,2} -- 수비수  Center,  Center, Forward
                              -- 공격수   Guard, Forward,  Center
							  -- 1, 2, 3 > 1, 3, 2

MarkTable_3on3[ 49] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[ 50] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[ 51] = {1,3,2} -- 수비수  Center,  Center, Forward
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[ 52] = {1,3,2} -- 수비수  Center,  Center, Forward
                              -- 공격수   Guard,   Guard, Forward
							  -- 1, 2, 3 > 1, 3, 2

MarkTable_3on3[ 53] = {1,2,3} -- 수비수  Center,  Center, Forward
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[ 54] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[ 55] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[ 56] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[ 57] = {1,3,2} -- 수비수  Center,  Center,   Guard
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[ 58] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[ 59] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[ 60] = {1,3,2} -- 수비수  Center,  Center,   Guard
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[ 61] = {1,3,2} -- 수비수  Center,  Center,   Guard
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[ 62] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[ 63] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[ 64] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[ 65] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[ 66] = {1,3,2} -- 수비수  Center,  Center,   Guard
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[ 67] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[ 68] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[ 69] = {1,3,2} -- 수비수  Center,  Center,   Guard
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[ 70] = {1,3,2} -- 수비수  Center,  Center,   Guard
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[ 71] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[ 72] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[ 73] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[ 74] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[ 75] = {1,3,2} -- 수비수  Center,  Center,   Guard
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[ 76] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[ 77] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[ 78] = {1,3,2} -- 수비수  Center,  Center,   Guard
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[ 79] = {1,3,2} -- 수비수  Center,  Center,   Guard
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[ 80] = {1,2,3} -- 수비수  Center,  Center,   Guard
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[ 81] = {1,2,3} -- 수비수  Center, Forward,  Center
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[ 82] = {1,3,2} -- 수비수  Center, Forward,  Center
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[ 83] = {1,3,2} -- 수비수  Center, Forward,  Center
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[ 84] = {1,2,3} -- 수비수  Center, Forward,  Center
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[ 85] = {1,2,3} -- 수비수  Center, Forward,  Center
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[ 86] = {1,3,2} -- 수비수  Center, Forward,  Center
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[ 87] = {1,2,3} -- 수비수  Center, Forward,  Center
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[ 88] = {1,2,3} -- 수비수  Center, Forward,  Center
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[ 89] = {1,2,3} -- 수비수  Center, Forward,  Center
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[ 90] = {2,1,3} -- 수비수  Center, Forward,  Center
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[ 91] = {2,1,3} -- 수비수  Center, Forward,  Center
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[ 92] = {1,3,2} -- 수비수  Center, Forward,  Center
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[ 93] = {1,2,3} -- 수비수  Center, Forward,  Center
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[ 94] = {1,2,3} -- 수비수  Center, Forward,  Center
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[ 95] = {1,3,2} -- 수비수  Center, Forward,  Center
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[ 96] = {1,2,3} -- 수비수  Center, Forward,  Center
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[ 97] = {1,2,3} -- 수비수  Center, Forward,  Center
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[ 98] = {1,2,3} -- 수비수  Center, Forward,  Center
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[ 99] = {2,1,3} -- 수비수  Center, Forward,  Center
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[100] = {2,1,3} -- 수비수  Center, Forward,  Center
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[101] = {2,1,3} -- 수비수  Center, Forward,  Center
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[102] = {2,1,3} -- 수비수  Center, Forward,  Center
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[103] = {2,1,3} -- 수비수  Center, Forward,  Center
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[104] = {2,1,3} -- 수비수  Center, Forward,  Center
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[105] = {1,2,3} -- 수비수  Center, Forward,  Center
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[106] = {1,2,3} -- 수비수  Center, Forward,  Center
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[107] = {1,2,3} -- 수비수  Center, Forward,  Center
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[108] = {1,2,3} -- 수비수  Center, Forward, Forward
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[109] = {1,2,3} -- 수비수  Center, Forward, Forward
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[110] = {1,2,3} -- 수비수  Center, Forward, Forward
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[111] = {1,2,3} -- 수비수  Center, Forward, Forward
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[112] = {1,2,3} -- 수비수  Center, Forward, Forward
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[113] = {1,2,3} -- 수비수  Center, Forward, Forward
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[114] = {1,2,3} -- 수비수  Center, Forward, Forward
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[115] = {1,2,3} -- 수비수  Center, Forward, Forward
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[116] = {1,2,3} -- 수비수  Center, Forward, Forward
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[117] = {2,1,3} -- 수비수  Center, Forward, Forward
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[118] = {2,1,3} -- 수비수  Center, Forward, Forward
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[119] = {2,1,3} -- 수비수  Center, Forward, Forward
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[120] = {3,1,2} -- 수비수  Center, Forward, Forward
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[121] = {1,2,3} -- 수비수  Center, Forward, Forward
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[122] = {1,2,3} -- 수비수  Center, Forward, Forward
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[123] = {3,1,2} -- 수비수  Center, Forward, Forward
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[124] = {1,2,3} -- 수비수  Center, Forward, Forward
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[125] = {1,2,3} -- 수비수  Center, Forward, Forward
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[126] = {2,1,3} -- 수비수  Center, Forward, Forward
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[127] = {2,1,3} -- 수비수  Center, Forward, Forward
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[128] = {2,1,3} -- 수비수  Center, Forward, Forward
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[129] = {3,1,2} -- 수비수  Center, Forward, Forward
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[130] = {2,1,3} -- 수비수  Center, Forward, Forward
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[131] = {2,1,3} -- 수비수  Center, Forward, Forward
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[132] = {3,1,2} -- 수비수  Center, Forward, Forward
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[133] = {1,2,3} -- 수비수  Center, Forward, Forward
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[134] = {1,2,3} -- 수비수  Center, Forward, Forward
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[135] = {1,2,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[136] = {1,2,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[137] = {1,2,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[138] = {1,3,2} -- 수비수  Center, Forward,   Guard
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[139] = {1,2,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[140] = {1,2,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[141] = {1,3,2} -- 수비수  Center, Forward,   Guard
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[142] = {1,3,2} -- 수비수  Center, Forward,   Guard
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[143] = {1,2,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[144] = {2,1,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수 Forward,  Center,  Center
							  -- 1, 2, 3, > 2, 1, 3

MarkTable_3on3[145] = {2,1,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[146] = {2,1,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[147] = {3,1,2} -- 수비수  Center, Forward,   Guard
                              -- 공격수 Forward, Forward,  Center
							  -- 3, 1, 3 > 3, 1, 2

MarkTable_3on3[148] = {1,2,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[149] = {1,2,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[150] = {3,1,2} -- 수비수  Center, Forward,   Guard
                              -- 공격수 Forward,   Guard,  Center
							  -- 3, 1, 3 > 3, 1, 2

MarkTable_3on3[151] = {1,3,2} -- 수비수  Center, Forward,   Guard
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[152] = {1,2,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[153] = {2,1,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수   Guard,  Center,  Center
							  -- 1, 2, 3 > 2, 1, 3

MarkTable_3on3[154] = {2,1,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[155] = {2,1,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[156] = {3,1,2} -- 수비수  Center, Forward,   Guard
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[157] = {2,1,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[158] = {2,1,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[159] = {3,1,2} -- 수비수  Center, Forward,   Guard
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[160] = {1,3,2} -- 수비수  Center, Forward,   Guard
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[161] = {1,2,3} -- 수비수  Center, Forward,   Guard
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[162] = {1,2,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[163] = {1,3,2} -- 수비수  Center,   Guard,  Center
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[164] = {1,3,2} -- 수비수  Center,   Guard,  Center
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[165] = {1,2,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[166] = {1,2,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[167] = {1,3,2} -- 수비수  Center,   Guard,  Center
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[168] = {1,2,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[169] = {1,2,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[170] = {1,2,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[171] = {2,1,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[172] = {2,1,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[173] = {1,3,2} -- 수비수  Center,   Guard,  Center
                              -- 공격수 Forward,  Center,   Guard
							  -- 2, 1, 3 > 1, 3, 2

MarkTable_3on3[174] = {1,2,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[175] = {1,2,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[176] = {1,3,2} -- 수비수  Center,   Guard,  Center
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[177] = {1,2,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[178] = {1,2,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[179] = {1,2,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[180] = {2,1,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[181] = {2,1,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[182] = {2,1,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[183] = {2,1,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[184] = {2,1,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[185] = {2,1,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[186] = {1,2,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[187] = {1,2,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[188] = {1,2,3} -- 수비수  Center,   Guard,  Center
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[189] = {1,2,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[190] = {1,3,2} -- 수비수  Center,   Guard, Forward
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[191] = {1,3,2} -- 수비수  Center,   Guard, Forward
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[192] = {1,2,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[193] = {1,2,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[194] = {1,3,2} -- 수비수  Center,   Guard, Forward
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[195] = {1,2,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[196] = {1,2,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[197] = {1,2,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[198] = {2,1,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[199] = {2,1,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[200] = {2,1,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[201] = {3,1,2} -- 수비수  Center,   Guard, Forward
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[202] = {1,2,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[203] = {1,3,2} -- 수비수  Center,   Guard, Forward
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[204] = {3,1,2} -- 수비수  Center,   Guard, Forward
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[205] = {1,2,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[206] = {1,2,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[207] = {2,1,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[208] = {2,1,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[209] = {2,1,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[210] = {3,1,2} -- 수비수  Center,   Guard, Forward
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[211] = {2,1,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[212] = {2,1,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[213] = {3,1,2} -- 수비수  Center,   Guard, Forward
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[214] = {1,2,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[215] = {1,2,3} -- 수비수  Center,   Guard, Forward
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[216] = {1,2,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[217] = {1,2,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[218] = {1,2,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[219] = {1,2,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[220] = {1,2,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[221] = {1,2,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[222] = {1,2,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[223] = {1,2,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[224] = {1,2,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[225] = {2,1,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[226] = {2,1,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[227] = {2,1,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[228] = {3,1,2} -- 수비수  Center,   Guard,   Guard
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[229] = {1,2,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[230] = {1,2,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[231] = {3,1,2} -- 수비수  Center,   Guard,   Guard
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[232] = {1,2,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[233] = {1,2,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[234] = {2,1,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[235] = {2,1,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[236] = {2,1,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[237] = {3,1,2} -- 수비수  Center,   Guard,   Guard
                              -- 공격수   Guard, Forward,  Center
							  -- 2, 1, 3 > 3, 1, 2

MarkTable_3on3[238] = {2,1,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[239] = {2,1,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[240] = {3,1,2} -- 수비수  Center,   Guard,   Guard
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[241] = {1,2,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[242] = {1,2,3} -- 수비수  Center,   Guard,   Guard
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[243] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[244] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[245] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[246] = {2,1,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[247] = {2,1,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[248] = {2,1,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[249] = {2,1,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[250] = {2,1,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[251] = {2,1,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[252] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[253] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[254] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[255] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[256] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[257] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[258] = {2,1,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수 Forward,   Guard,  Center
							  -- 1, 2, 3 > 2, 1, 3

MarkTable_3on3[259] = {2,1,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수 Forward,   Guard, Forward
							  -- 1, 2, 3, > 2, 1, 3

MarkTable_3on3[260] = {2,1,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[261] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[262] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[263] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[264] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[265] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[266] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[267] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[268] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[269] = {1,2,3} -- 수비수 Forward,  Center,  Center
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[270] = {1,2,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[271] = {1,2,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[272] = {1,2,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[273] = {2,1,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[274] = {2,1,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[275] = {2,1,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[276] = {2,1,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[277] = {2,1,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[278] = {2,1,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[279] = {1,2,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[280] = {1,2,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[281] = {1,2,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[282] = {1,3,2} -- 수비수 Forward,  Center, Forward
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[283] = {1,2,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[284] = {1,2,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[285] = {1,3,2} -- 수비수 Forward,  Center, Forward
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[286] = {1,3,2} -- 수비수 Forward,  Center, Forward
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[287] = {2,1,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수 Forward,   Guard,   Guard
							  -- 1, 2, 3 > 2, 1, 3

MarkTable_3on3[288] = {1,2,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[289] = {1,2,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[290] = {1,2,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[291] = {1,3,2} -- 수비수 Forward,  Center, Forward
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[292] = {1,2,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[293] = {1,2,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[294] = {1,3,2} -- 수비수 Forward,  Center, Forward
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[295] = {1,3,2} -- 수비수 Forward,  Center, Forward
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[296] = {1,2,3} -- 수비수 Forward,  Center, Forward
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[297] = {1,2,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[298] = {1,2,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[299] = {1,2,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[300] = {1,3,2} -- 수비수 Forward,  Center,   Guard
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[301] = {2,1,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[302] = {2,1,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[303] = {1,3,2} -- 수비수 Forward,  Center,   Guard
                              -- 공격수  Center,   Guard,  Center
							  -- 2, 1, 3 > 1, 3, 2

MarkTable_3on3[304] = {2,1,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[305] = {2,1,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[306] = {1,2,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[307] = {1,2,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[308] = {1,2,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[309] = {1,3,2} -- 수비수 Forward,  Center,   Guard
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[310] = {1,2,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[311] = {1,2,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[312] = {1,3,2} -- 수비수 Forward,  Center,   Guard
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[313] = {1,3,2} -- 수비수 Forward,  Center,   Guard
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[314] = {1,2,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[315] = {1,2,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[316] = {1,2,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[317] = {1,2,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[318] = {1,3,2} -- 수비수 Forward,  Center,   Guard
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[319] = {1,2,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[320] = {1,2,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[321] = {1,3,2} -- 수비수 Forward,  Center,   Guard
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[322] = {1,3,2} -- 수비수 Forward,  Center,   Guard
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[323] = {1,2,3} -- 수비수 Forward,  Center,   Guard
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[324] = {1,2,3} -- 수비수 Forward, Forward,  Center
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[325] = {1,3,2} -- 수비수 Forward, Forward,  Center
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[326] = {1,3,2} -- 수비수 Forward, Forward,  Center
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[327] = {1,2,3} -- 수비수 Forward, Forward,  Center
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[328] = {3,1,2} -- 수비수 Forward, Forward,  Center
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[329] = {3,1,2} -- 수비수 Forward, Forward,  Center
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[330] = {1,2,3} -- 수비수 Forward, Forward,  Center
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[331] = {3,1,2} -- 수비수 Forward, Forward,  Center
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[332] = {3,1,2} -- 수비수 Forward, Forward,  Center
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[333] = {1,2,3} -- 수비수 Forward, Forward,  Center
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[334] = {1,3,2} -- 수비수 Forward, Forward,  Center
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[335] = {1,3,2} -- 수비수 Forward, Forward,  Center
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[336] = {1,2,3} -- 수비수 Forward, Forward,  Center
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[337] = {1,2,3} -- 수비수 Forward, Forward,  Center
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[338] = {1,3,2} -- 수비수 Forward, Forward,  Center
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[339] = {1,2,3} -- 수비수 Forward, Forward,  Center
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[340] = {1,2,3} -- 수비수 Forward, Forward,  Center
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[341] = {1,2,3} -- 수비수 Forward, Forward,  Center
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[342] = {1,2,3} -- 수비수 Forward, Forward,  Center
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[343] = {1,3,2} -- 수비수 Forward, Forward,  Center
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[344] = {1,3,2} -- 수비수 Forward, Forward,  Center
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[345] = {1,2,3} -- 수비수 Forward, Forward,  Center
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[346] = {1,2,3} -- 수비수 Forward, Forward,  Center
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[347] = {1,3,2} -- 수비수 Forward, Forward,  Center
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[348] = {1,2,3} -- 수비수 Forward, Forward,  Center
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[349] = {1,2,3} -- 수비수 Forward, Forward,  Center
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[350] = {1,2,3} -- 수비수 Forward, Forward,  Center
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[351] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[352] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[353] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[354] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[355] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[356] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[357] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[358] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[359] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[360] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[361] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[362] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[363] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[364] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[365] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[366] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[367] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[368] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[369] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[370] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[371] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[372] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[373] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[374] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[375] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[376] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[377] = {1,2,3} -- 수비수 Forward, Forward, Forward
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[378] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[379] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[380] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[381] = {1,3,2} -- 수비수 Forward, Forward,   Guard
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[382] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[383] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[384] = {1,3,2} -- 수비수 Forward, Forward,   Guard
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[385] = {1,3,2} -- 수비수 Forward, Forward,   Guard
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[386] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[387] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[388] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[389] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[390] = {1,3,2} -- 수비수 Forward, Forward,   Guard
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[391] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[392] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[393] = {1,3,2} -- 수비수 Forward, Forward,   Guard
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[394] = {1,3,2} -- 수비수 Forward, Forward,   Guard
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[395] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[396] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[397] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[398] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[399] = {1,3,2} -- 수비수 Forward, Forward,   Guard
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[400] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[401] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[402] = {1,3,2} -- 수비수 Forward, Forward,   Guard
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[403] = {1,3,2} -- 수비수 Forward, Forward,   Guard
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[404] = {1,2,3} -- 수비수 Forward, Forward,   Guard
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[405] = {1,2,3} -- 수비수 Forward,   Guard,  Center
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[406] = {1,3,2} -- 수비수 Forward,   Guard,  Center
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[407] = {1,3,2} -- 수비수 Forward,   Guard,  Center
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[408] = {1,2,3} -- 수비수 Forward,   Guard,  Center
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[409] = {2,3,1} -- 수비수 Forward,   Guard,  Center
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[410] = {2,3,1} -- 수비수 Forward,   Guard,  Center
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[411] = {1,2,3} -- 수비수 Forward,   Guard,  Center
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[412] = {2,3,1} -- 수비수 Forward,   Guard,  Center
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[413] = {2,3,1} -- 수비수 Forward,   Guard,  Center
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[414] = {2,1,3} -- 수비수 Forward,   Guard,  Center
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[415] = {1,3,2} -- 수비수 Forward,   Guard,  Center
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[416] = {1,3,2} -- 수비수 Forward,   Guard,  Center
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[417] = {1,2,3} -- 수비수 Forward,   Guard,  Center
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[418] = {1,2,3} -- 수비수 Forward,   Guard,  Center
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[419] = {1,3,2} -- 수비수 Forward,   Guard,  Center
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[420] = {1,2,3} -- 수비수 Forward,   Guard,  Center
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[421] = {1,2,3} -- 수비수 Forward,   Guard,  Center
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[422] = {1,2,3} -- 수비수 Forward,   Guard,  Center
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[423] = {2,1,3} -- 수비수 Forward,   Guard,  Center
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[424] = {1,3,2} -- 수비수 Forward,   Guard,  Center
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[425] = {1,3,2} -- 수비수 Forward,   Guard,  Center
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[426] = {2,1,3} -- 수비수 Forward,   Guard,  Center
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[427] = {2,1,3} -- 수비수 Forward,   Guard,  Center
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[428] = {1,3,2} -- 수비수 Forward,   Guard,  Center
                              -- 공격수   Guard, Forward,   Guard
							  -- 2, 1, 3 > 1, 3, 2

MarkTable_3on3[429] = {1,2,3} -- 수비수 Forward,   Guard,  Center
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[430] = {1,2,3} -- 수비수 Forward,   Guard,  Center
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[431] = {1,2,3} -- 수비수 Forward,   Guard,  Center
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[432] = {1,2,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[433] = {1,3,2} -- 수비수 Forward,   Guard, Forward
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[434] = {1,3,2} -- 수비수 Forward,   Guard, Forward
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[435] = {1,2,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[436] = {1,2,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[437] = {1,3,2} -- 수비수 Forward,   Guard, Forward
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[438] = {1,2,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[439] = {1,2,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[440] = {1,2,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[441] = {2,1,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[442] = {1,3,2} -- 수비수 Forward,   Guard, Forward
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[443] = {1,3,2} -- 수비수 Forward,   Guard, Forward
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[444] = {1,2,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[445] = {1,2,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[446] = {1,3,2} -- 수비수 Forward,   Guard, Forward
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[447] = {1,2,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[448] = {1,2,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[449] = {1,2,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[450] = {2,1,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[451] = {2,1,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[452] = {2,1,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[453] = {2,1,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[454] = {2,1,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[455] = {2,1,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[456] = {1,2,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[457] = {1,2,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[458] = {1,2,3} -- 수비수 Forward,   Guard, Forward
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[459] = {1,2,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[460] = {1,2,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[461] = {1,2,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[462] = {1,2,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[463] = {1,2,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[464] = {1,2,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[465] = {1,2,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[466] = {1,2,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[467] = {1,2,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[468] = {2,1,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[469] = {2,1,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[470] = {2,1,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[471] = {3,1,2} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수 Forward, Forward,  Center
							  -- 1, 2, 3 > 3, 1, 2

MarkTable_3on3[472] = {1,2,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[473] = {1,2,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[474] = {3,1,2} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수 Forward,   Guard,  Center
							  --  1, 2, 3  > 3, 1, 2

MarkTable_3on3[475] = {1,2,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[476] = {1,2,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[477] = {2,1,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[478] = {2,1,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[479] = {2,1,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[480] = {3,1,2} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수   Guard, Forward,  Center
							  -- 2, 1, 3 > 3, 1, 2

MarkTable_3on3[481] = {2,1,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[482] = {2,1,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[483] = {3,1,2} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수   Guard,   Guard,  Center
							  -- 1, 2, 3 > 3, 1, 2

MarkTable_3on3[484] = {1,2,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[485] = {1,2,3} -- 수비수 Forward,   Guard,   Guard
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[486] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[487] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[488] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[489] = {2,1,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[490] = {2,1,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[491] = {2,1,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[492] = {2,1,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[493] = {2,1,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[494] = {2,1,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[495] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[496] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[497] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[498] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[499] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[500] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[501] = {2,1,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[502] = {2,1,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[503] = {2,1,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[504] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[505] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[506] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[507] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[508] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[509] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[510] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[511] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[512] = {1,2,3} -- 수비수   Guard,  Center,  Center
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[513] = {1,2,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[514] = {1,2,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[515] = {1,2,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[516] = {2,1,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[517] = {2,1,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[518] = {2,1,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[519] = {2,1,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[520] = {2,1,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[521] = {2,1,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[522] = {1,2,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[523] = {1,2,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[524] = {1,2,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[525] = {1,3,2} -- 수비수   Guard,  Center, Forward
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[526] = {1,2,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[527] = {1,2,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[528] = {1,3,2} -- 수비수   Guard,  Center, Forward
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[529] = {2,1,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[530] = {2,1,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[531] = {1,2,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[532] = {1,2,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[533] = {1,2,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[534] = {1,3,2} -- 수비수   Guard,  Center, Forward
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[535] = {1,2,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[536] = {1,2,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[537] = {1,3,2} -- 수비수   Guard,  Center, Forward
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[538] = {1,3,2} -- 수비수   Guard,  Center, Forward
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[539] = {1,2,3} -- 수비수   Guard,  Center, Forward
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[540] = {1,2,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[541] = {1,2,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[542] = {1,2,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[543] = {2,1,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[544] = {2,1,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[545] = {2,1,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[546] = {2,1,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[547] = {2,1,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[548] = {2,1,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[549] = {1,2,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[550] = {1,2,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[551] = {1,2,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[552] = {1,3,2} -- 수비수   Guard,  Center,   Guard
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[553] = {1,2,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[554] = {1,2,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[555] = {1,3,2} -- 수비수   Guard,  Center,   Guard
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[556] = {1,3,2} -- 수비수   Guard,  Center,   Guard
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[557] = {2,1,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[558] = {1,2,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[559] = {1,2,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[560] = {1,2,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[561] = {1,3,2} -- 수비수   Guard,  Center,   Guard
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[562] = {1,2,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[563] = {1,2,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[564] = {1,3,2} -- 수비수   Guard,  Center,   Guard
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[565] = {1,3,2} -- 수비수   Guard,  Center,   Guard
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[566] = {1,2,3} -- 수비수   Guard,  Center,   Guard
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[567] = {1,2,3} -- 수비수   Guard, Forward,  Center
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[568] = {1,3,2} -- 수비수   Guard, Forward,  Center
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[569] = {1,3,2} -- 수비수   Guard, Forward,  Center
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[570] = {2,1,3} -- 수비수   Guard, Forward,  Center
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[571] = {2,3,1} -- 수비수   Guard, Forward,  Center
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[572] = {2,3,1} -- 수비수   Guard, Forward,  Center
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[573] = {2,1,3} -- 수비수   Guard, Forward,  Center
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[574] = {2,3,1} -- 수비수   Guard, Forward,  Center
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[575] = {2,3,1} -- 수비수   Guard, Forward,  Center
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[576] = {1,2,3} -- 수비수   Guard, Forward,  Center
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[577] = {1,3,2} -- 수비수   Guard, Forward,  Center
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[578] = {1,3,2} -- 수비수   Guard, Forward,  Center
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[579] = {1,2,3} -- 수비수   Guard, Forward,  Center
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[580] = {1,2,3} -- 수비수   Guard, Forward,  Center
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[581] = {1,3,2} -- 수비수   Guard, Forward,  Center
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[582] = {2,1,3} -- 수비수   Guard, Forward,  Center
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[583] = {2,1,3} -- 수비수   Guard, Forward,  Center
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[584] = {2,1,3} -- 수비수   Guard, Forward,  Center
                              -- 공격수 Forward,   Guard,   Guard
							  -- 1, 2, 3 > 2, 1, 3

MarkTable_3on3[585] = {1,2,3} -- 수비수   Guard, Forward,  Center
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[586] = {1,3,2} -- 수비수   Guard, Forward,  Center
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[587] = {1,3,2} -- 수비수   Guard, Forward,  Center
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[588] = {1,2,3} -- 수비수   Guard, Forward,  Center
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[589] = {1,2,3} -- 수비수   Guard, Forward,  Center
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[590] = {1,3,2} -- 수비수   Guard, Forward,  Center
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[591] = {1,2,3} -- 수비수   Guard, Forward,  Center
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[592] = {1,2,3} -- 수비수   Guard, Forward,  Center
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[593] = {1,2,3} -- 수비수   Guard, Forward,  Center
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[594] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[595] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[596] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[597] = {2,1,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[598] = {2,1,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[599] = {2,1,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[600] = {2,1,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[601] = {2,1,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[602] = {2,1,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[603] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[604] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[605] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[606] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[607] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[608] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[609] = {2,1,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[610] = {2,1,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[611] = {2,1,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[612] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[613] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[614] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[615] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[616] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[617] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[618] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[619] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[620] = {1,2,3} -- 수비수   Guard, Forward, Forward
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[621] = {1,2,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[622] = {1,2,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[623] = {1,2,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[624] = {2,1,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[625] = {2,1,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[626] = {2,1,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[627] = {2,1,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[628] = {2,1,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[629] = {2,1,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[630] = {1,2,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[631] = {1,2,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[632] = {1,2,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[633] = {1,3,2} -- 수비수   Guard, Forward,   Guard
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[634] = {1,2,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[635] = {1,2,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[636] = {1,3,2} -- 수비수   Guard, Forward,   Guard
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[637] = {2,1,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[638] = {2,1,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[639] = {1,2,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[640] = {1,2,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[641] = {1,2,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[642] = {1,3,2} -- 수비수   Guard, Forward,   Guard
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[643] = {1,2,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[644] = {1,2,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[645] = {1,3,2} -- 수비수   Guard, Forward,   Guard
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[646] = {1,3,2} -- 수비수   Guard, Forward,   Guard
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[647] = {1,2,3} -- 수비수   Guard, Forward,   Guard
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[648] = {1,2,3} -- 수비수   Guard,   Guard,  Center
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[649] = {1,3,2} -- 수비수   Guard,   Guard,  Center
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[650] = {1,3,2} -- 수비수   Guard,   Guard,  Center
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[651] = {1,2,3} -- 수비수   Guard,   Guard,  Center
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[652] = {2,3,1} -- 수비수   Guard,   Guard,  Center
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[653] = {2,3,1} -- 수비수   Guard,   Guard,  Center
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[654] = {1,2,3} -- 수비수   Guard,   Guard,  Center
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[655] = {2,3,1} -- 수비수   Guard,   Guard,  Center
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[656] = {2,3,1} -- 수비수   Guard,   Guard,  Center
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[657] = {1,2,3} -- 수비수   Guard,   Guard,  Center
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[658] = {1,3,2} -- 수비수   Guard,   Guard,  Center
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[659] = {1,3,2} -- 수비수   Guard,   Guard,  Center
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[660] = {1,2,3} -- 수비수   Guard,   Guard,  Center
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[661] = {1,2,3} -- 수비수   Guard,   Guard,  Center
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[662] = {1,3,2} -- 수비수   Guard,   Guard,  Center
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[663] = {1,2,3} -- 수비수   Guard,   Guard,  Center
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[664] = {1,2,3} -- 수비수   Guard,   Guard,  Center
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[665] = {1,2,3} -- 수비수   Guard,   Guard,  Center
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[666] = {1,2,3} -- 수비수   Guard,   Guard,  Center
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[667] = {1,3,2} -- 수비수   Guard,   Guard,  Center
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[668] = {1,3,2} -- 수비수   Guard,   Guard,  Center
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[669] = {1,2,3} -- 수비수   Guard,   Guard,  Center
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[670] = {1,2,3} -- 수비수   Guard,   Guard,  Center
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[671] = {1,3,2} -- 수비수   Guard,   Guard,  Center
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[672] = {1,2,3} -- 수비수   Guard,   Guard,  Center
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[673] = {1,2,3} -- 수비수   Guard,   Guard,  Center
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[674] = {1,2,3} -- 수비수   Guard,   Guard,  Center
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[675] = {1,2,3} -- 수비수   Guard,   Guard, Forward
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[676] = {1,3,2} -- 수비수   Guard,   Guard, Forward
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[677] = {1,3,2} -- 수비수   Guard,   Guard, Forward
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[678] = {1,2,3} -- 수비수   Guard,   Guard, Forward
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[679] = {2,3,1} -- 수비수   Guard,   Guard, Forward
                              -- 공격수  Center, Forward, Forward
							  -- 1, 2, 3 > 2, 3, 1

MarkTable_3on3[680] = {2,3,1} -- 수비수   Guard,   Guard, Forward
                              -- 공격수  Center, Forward,   Guard
							  -- 1, 3, 2 > 2, 3, 1

MarkTable_3on3[681] = {1,2,3} -- 수비수   Guard,   Guard, Forward
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[682] = {2,3,1} -- 수비수   Guard,   Guard, Forward
                              -- 공격수  Center,   Guard, Forward
							  -- 1, 2, 3 > 2, 3, 1

MarkTable_3on3[683] = {2,3,1} -- 수비수   Guard,   Guard, Forward
                              -- 공격수  Center,   Guard,   Guard
							  -- 1, 2, 3 > 2, 3, 1

MarkTable_3on3[684] = {1,2,3} -- 수비수   Guard,   Guard, Forward
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[685] = {1,3,2} -- 수비수   Guard,   Guard, Forward
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[686] = {1,3,2} -- 수비수   Guard,   Guard, Forward
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[687] = {1,2,3} -- 수비수   Guard,   Guard, Forward
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[688] = {1,2,3} -- 수비수   Guard,   Guard, Forward
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[689] = {1,3,2} -- 수비수   Guard,   Guard, Forward
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[690] = {1,2,3} -- 수비수   Guard,   Guard, Forward
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[691] = {1,2,3} -- 수비수   Guard,   Guard, Forward
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[692] = {1,2,3} -- 수비수   Guard,   Guard, Forward
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[693] = {1,2,3} -- 수비수   Guard,   Guard, Forward
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[694] = {1,3,2} -- 수비수   Guard,   Guard, Forward
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[695] = {1,3,2} -- 수비수   Guard,   Guard, Forward
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[696] = {1,2,3} -- 수비수   Guard,   Guard, Forward
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[697] = {1,2,3} -- 수비수   Guard,   Guard, Forward
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[698] = {1,3,2} -- 수비수   Guard,   Guard, Forward
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[699] = {1,2,3} -- 수비수   Guard,   Guard, Forward
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[700] = {1,2,3} -- 수비수   Guard,   Guard, Forward
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[701] = {1,2,3} -- 수비수   Guard,   Guard, Forward
                              -- 공격수   Guard,   Guard,   Guard

MarkTable_3on3[702] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수  Center,  Center,  Center

MarkTable_3on3[703] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수  Center,  Center, Forward

MarkTable_3on3[704] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수  Center,  Center,   Guard

MarkTable_3on3[705] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수  Center, Forward,  Center

MarkTable_3on3[706] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수  Center, Forward, Forward

MarkTable_3on3[707] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수  Center, Forward,   Guard

MarkTable_3on3[708] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수  Center,   Guard,  Center

MarkTable_3on3[709] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수  Center,   Guard, Forward

MarkTable_3on3[710] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수  Center,   Guard,   Guard

MarkTable_3on3[711] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수 Forward,  Center,  Center

MarkTable_3on3[712] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수 Forward,  Center, Forward

MarkTable_3on3[713] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수 Forward,  Center,   Guard

MarkTable_3on3[714] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수 Forward, Forward,  Center

MarkTable_3on3[715] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수 Forward, Forward, Forward

MarkTable_3on3[716] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수 Forward, Forward,   Guard

MarkTable_3on3[717] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수 Forward,   Guard,  Center

MarkTable_3on3[718] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수 Forward,   Guard, Forward

MarkTable_3on3[719] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수 Forward,   Guard,   Guard

MarkTable_3on3[720] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수   Guard,  Center,  Center

MarkTable_3on3[721] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수   Guard,  Center, Forward

MarkTable_3on3[722] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수   Guard,  Center,   Guard

MarkTable_3on3[723] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수   Guard, Forward,  Center

MarkTable_3on3[724] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수   Guard, Forward, Forward

MarkTable_3on3[725] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수   Guard, Forward,   Guard

MarkTable_3on3[726] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수   Guard,   Guard,  Center

MarkTable_3on3[727] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수   Guard,   Guard, Forward

MarkTable_3on3[728] = {1,2,3} -- 수비수   Guard,   Guard,   Guard
                              -- 공격수   Guard,   Guard,   Guard


MarkTable_2on2 = {}
MarkTable_2on2[  0] = {1,2} -- 수비수  Center,  Center
                            -- 공격수  Center,  Center

MarkTable_2on2[  1] = {1,2} -- 수비수  Center,  Center
                            -- 공격수  Center, Forward

MarkTable_2on2[  2] = {1,2} -- 수비수  Center,  Center
                            -- 공격수  Center,   Guard

MarkTable_2on2[  3] = {1,2} -- 수비수  Center,  Center
                            -- 공격수 Forward,  Center

MarkTable_2on2[  4] = {1,2} -- 수비수  Center,  Center
                            -- 공격수 Forward, Forward

MarkTable_2on2[  5] = {1,2} -- 수비수  Center,  Center
                            -- 공격수 Forward,   Guard

MarkTable_2on2[  6] = {1,2} -- 수비수  Center,  Center
                            -- 공격수   Guard,  Center

MarkTable_2on2[  7] = {1,2} -- 수비수  Center,  Center
                            -- 공격수   Guard, Forward

MarkTable_2on2[  8] = {1,2} -- 수비수  Center,  Center
                            -- 공격수   Guard,   Guard

MarkTable_2on2[  9] = {1,2} -- 수비수  Center, Forward
                            -- 공격수  Center,  Center

MarkTable_2on2[ 10] = {1,2} -- 수비수  Center, Forward
                            -- 공격수  Center, Forward

MarkTable_2on2[ 11] = {1,2} -- 수비수  Center, Forward
                            -- 공격수  Center,   Guard

MarkTable_2on2[ 12] = {2,1} -- 수비수  Center, Forward
                            -- 공격수 Forward,  Center

MarkTable_2on2[ 13] = {1,2} -- 수비수  Center, Forward
                            -- 공격수 Forward, Forward

MarkTable_2on2[ 14] = {1,2} -- 수비수  Center, Forward
                            -- 공격수 Forward,   Guard

MarkTable_2on2[ 15] = {2,1} -- 수비수  Center, Forward
                            -- 공격수   Guard,  Center

MarkTable_2on2[ 16] = {2,1} -- 수비수  Center, Forward
                            -- 공격수   Guard, Forward

MarkTable_2on2[ 17] = {1,2} -- 수비수  Center, Forward
                            -- 공격수   Guard,   Guard

MarkTable_2on2[ 18] = {1,2} -- 수비수  Center,   Guard
                            -- 공격수  Center,  Center

MarkTable_2on2[ 19] = {1,2} -- 수비수  Center,   Guard
                            -- 공격수  Center, Forward

MarkTable_2on2[ 20] = {1,2} -- 수비수  Center,   Guard
                            -- 공격수  Center,   Guard

MarkTable_2on2[ 21] = {2,1} -- 수비수  Center,   Guard
                            -- 공격수 Forward,  Center

MarkTable_2on2[ 22] = {1,2} -- 수비수  Center,   Guard
                            -- 공격수 Forward, Forward

MarkTable_2on2[ 23] = {1,2} -- 수비수  Center,   Guard
                            -- 공격수 Forward,   Guard

MarkTable_2on2[ 24] = {2,1} -- 수비수  Center,   Guard
                            -- 공격수   Guard,  Center

MarkTable_2on2[ 25] = {2,1} -- 수비수  Center,   Guard
                            -- 공격수   Guard, Forward

MarkTable_2on2[ 26] = {1,2} -- 수비수  Center,   Guard
                            -- 공격수   Guard,   Guard

MarkTable_2on2[ 27] = {1,2} -- 수비수 Forward,  Center
                            -- 공격수  Center,  Center

MarkTable_2on2[ 28] = {2,1} -- 수비수 Forward,  Center
                            -- 공격수  Center, Forward

MarkTable_2on2[ 29] = {2,1} -- 수비수 Forward,  Center
                            -- 공격수  Center,   Guard

MarkTable_2on2[ 30] = {1,2} -- 수비수 Forward,  Center
                            -- 공격수 Forward,  Center

MarkTable_2on2[ 31] = {1,2} -- 수비수 Forward,  Center
                            -- 공격수 Forward, Forward

MarkTable_2on2[ 32] = {2,1} -- 수비수 Forward,  Center
                            -- 공격수 Forward,   Guard

MarkTable_2on2[ 33] = {1,2} -- 수비수 Forward,  Center
                            -- 공격수   Guard,  Center

MarkTable_2on2[ 34] = {1,2} -- 수비수 Forward,  Center
                            -- 공격수   Guard, Forward

MarkTable_2on2[ 35] = {1,2} -- 수비수 Forward,  Center
                            -- 공격수   Guard,   Guard

MarkTable_2on2[ 36] = {1,2} -- 수비수 Forward, Forward
                            -- 공격수  Center,  Center

MarkTable_2on2[ 37] = {1,2} -- 수비수 Forward, Forward
                            -- 공격수  Center, Forward

MarkTable_2on2[ 38] = {1,2} -- 수비수 Forward, Forward
                            -- 공격수  Center,   Guard

MarkTable_2on2[ 39] = {1,2} -- 수비수 Forward, Forward
                            -- 공격수 Forward,  Center

MarkTable_2on2[ 40] = {1,2} -- 수비수 Forward, Forward
                            -- 공격수 Forward, Forward

MarkTable_2on2[ 41] = {1,2} -- 수비수 Forward, Forward
                            -- 공격수 Forward,   Guard

MarkTable_2on2[ 42] = {1,2} -- 수비수 Forward, Forward
                            -- 공격수   Guard,  Center

MarkTable_2on2[ 43] = {1,2} -- 수비수 Forward, Forward
                            -- 공격수   Guard, Forward

MarkTable_2on2[ 44] = {1,2} -- 수비수 Forward, Forward
                            -- 공격수   Guard,   Guard

MarkTable_2on2[ 45] = {1,2} -- 수비수 Forward,   Guard
                            -- 공격수  Center,  Center

MarkTable_2on2[ 46] = {1,2} -- 수비수 Forward,   Guard
                            -- 공격수  Center, Forward

MarkTable_2on2[ 47] = {1,2} -- 수비수 Forward,   Guard
                            -- 공격수  Center,   Guard

MarkTable_2on2[ 48] = {2,1} -- 수비수 Forward,   Guard
                            -- 공격수 Forward,  Center

MarkTable_2on2[ 49] = {1,2} -- 수비수 Forward,   Guard
                            -- 공격수 Forward, Forward

MarkTable_2on2[ 50] = {1,2} -- 수비수 Forward,   Guard
                            -- 공격수 Forward,   Guard

MarkTable_2on2[ 51] = {2,1} -- 수비수 Forward,   Guard
                            -- 공격수   Guard,  Center

MarkTable_2on2[ 52] = {2,1} -- 수비수 Forward,   Guard
                            -- 공격수   Guard, Forward

MarkTable_2on2[ 53] = {1,2} -- 수비수 Forward,   Guard
                            -- 공격수   Guard,   Guard

MarkTable_2on2[ 54] = {1,2} -- 수비수   Guard,  Center
                            -- 공격수  Center,  Center

MarkTable_2on2[ 55] = {2,1} -- 수비수   Guard,  Center
                            -- 공격수  Center, Forward

MarkTable_2on2[ 56] = {2,1} -- 수비수   Guard,  Center
                            -- 공격수  Center,   Guard

MarkTable_2on2[ 57] = {1,2} -- 수비수   Guard,  Center
                            -- 공격수 Forward,  Center

MarkTable_2on2[ 58] = {1,2} -- 수비수   Guard,  Center
                            -- 공격수 Forward, Forward

MarkTable_2on2[ 59] = {2,1} -- 수비수   Guard,  Center
                            -- 공격수 Forward,   Guard

MarkTable_2on2[ 60] = {1,2} -- 수비수   Guard,  Center
                            -- 공격수   Guard,  Center

MarkTable_2on2[ 61] = {1,2} -- 수비수   Guard,  Center
                            -- 공격수   Guard, Forward

MarkTable_2on2[ 62] = {1,2} -- 수비수   Guard,  Center
                            -- 공격수   Guard,   Guard

MarkTable_2on2[ 63] = {1,2} -- 수비수   Guard, Forward
                            -- 공격수  Center,  Center

MarkTable_2on2[ 64] = {2,1} -- 수비수   Guard, Forward
                            -- 공격수  Center, Forward

MarkTable_2on2[ 65] = {2,1} -- 수비수   Guard, Forward
                            -- 공격수  Center,   Guard

MarkTable_2on2[ 66] = {1,2} -- 수비수   Guard, Forward
                            -- 공격수 Forward,  Center

MarkTable_2on2[ 67] = {1,2} -- 수비수   Guard, Forward
                            -- 공격수 Forward, Forward

MarkTable_2on2[ 68] = {2,1} -- 수비수   Guard, Forward
                            -- 공격수 Forward,   Guard

MarkTable_2on2[ 69] = {1,2} -- 수비수   Guard, Forward
                            -- 공격수   Guard,  Center

MarkTable_2on2[ 70] = {1,2} -- 수비수   Guard, Forward
                            -- 공격수   Guard, Forward

MarkTable_2on2[ 71] = {1,2} -- 수비수   Guard, Forward
                            -- 공격수   Guard,   Guard

MarkTable_2on2[ 72] = {1,2} -- 수비수   Guard,   Guard
                            -- 공격수  Center,  Center

MarkTable_2on2[ 73] = {1,2} -- 수비수   Guard,   Guard
                            -- 공격수  Center, Forward

MarkTable_2on2[ 74] = {1,2} -- 수비수   Guard,   Guard
                            -- 공격수  Center,   Guard

MarkTable_2on2[ 75] = {1,2} -- 수비수   Guard,   Guard
                            -- 공격수 Forward,  Center

MarkTable_2on2[ 76] = {1,2} -- 수비수   Guard,   Guard
                            -- 공격수 Forward, Forward

MarkTable_2on2[ 77] = {1,2} -- 수비수   Guard,   Guard
                            -- 공격수 Forward,   Guard

MarkTable_2on2[ 78] = {1,2} -- 수비수   Guard,   Guard
                            -- 공격수   Guard,  Center

MarkTable_2on2[ 79] = {1,2} -- 수비수   Guard,   Guard
                            -- 공격수   Guard, Forward

MarkTable_2on2[ 80] = {1,2} -- 수비수   Guard,   Guard
                            -- 공격수   Guard,   Guard



-- bhcho 070618
GZMinX = 9.5
GZMaxX = 11
GZMinZ = -2
GZMaxZ = 2
MZMinX = 6
MZMaxX = 11
MZMinZ = -4
MZMaxZ = 4
TZMinX = 4
TZMaxX = 11
TZMinZ = -6.5
TZMaxZ = 6.5

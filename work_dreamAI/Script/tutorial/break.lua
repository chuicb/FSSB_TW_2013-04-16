--// TUTO_SCENE_BREAK :
--/******************************
--* 101		1st dialog, AI catch ball and move to 1
--* 102		2nd dialog
--* 203		player moves toward AI char
--* 104		3rd dialog (간다~!), AI char uses breakthrough (돌파)
--* 105		4th dialog, AI char moves to 2, and pass the ball
--* 106		5th dialog
--* 207		player can not move, breakthrough try
--* 108		success
--* -1		final step
--****************************/

---------------
-- INCLUDE
---------------
-- 에이전트 프로파일 포함
--dofile("dreamAI/Script/tuto_profile.lua")	
-- 기본 AI 숫지
--dofile("dreamAI/Script/tuto_const.lua")	
-- 기본 AI 함수
--dofile("dreamAI/Script/tuto_functions.lua")	

-----------------
-- VALUES
----------------

DIST_Evade = 0.2

In = {}
Out = {}
Adaptor = {}

STATE_TutoStart = 0
STATE_TutoPass = 1
STATE_TutoMove = 2
STATE_TutoBreak = 2

StayPoints = 
{
	{x=5.6, z=0},
	{x=10, z=0},
	{x=8.5, z=0},		-- to face the player
}

CurrentPoint = 1
FrameCountNewDir = 0
FrameCountBreak = 0
FRAMECOUNTBREAK_END = 15

FRAMECOUNTNEWDIR_UPDATE = 6
DIST_POINT_MAX = 0.3

TutoState = STATE_TutoStart

STATE_TutoTest =
{
	"(break) start",	
	"(break) pass",
	"(break) move",
	"(break) break",
}

bIsTuto = true		-- to avoid A key release in fntCommon (tuto_functions.lua)
bIsClear = false
-----------------
-- ACTION
----------------

-- move to position, return true if moved, false if close to the point
function MoveToPointAction(pAgent)
Out:Debug(CurrentPoint)
	pLoc = In:GetLocation(pAgent)
	NextDir = SVector(StayPoints[CurrentPoint].x - pLoc:GetX() , 0, StayPoints[CurrentPoint].z - pLoc:GetZ() )
	len = NextDir:Length()

	if len < DIST_POINT_MAX then
		stop(pAgent)
		FrameCountNewDir = FRAMECOUNTNEWDIR_UPDATE		-- change immediatly the direction next update
		return false
	end
	
	FrameCountNewDir = FrameCountNewDir + 1
	
	if FrameCountNewDir < FRAMECOUNTNEWDIR_UPDATE then
		return true
	end
	
	FrameCountNewDir = 0	
	GenDirKey(pAgent, NextDir)
	
	EvadeMove(pAgent, NextDir)
	return true
end


function PassAction(pAgent)
		Out:SendKeycode(pAgent, GF_KEYCODE_S, true)
		FrameCountHasBall = 0
end

function CatchAction(pAgent)
	NextDir = In:GetBallLocation() - In:GetLocation(pAgent)
	GenDirKey(pAgent, NextDir)
	
	EvadeMove(pAgent, NextDir)
end

function BreakthroughAction(pAgent)
		Out:SendKeycode(pAgent, GF_KEYCODE_A, true)
		GenDirKey(pAgent, SVector(0,0,1))	
end


function TutoChangeState(state, noChange)		-- test : no use of NoChange
	TutoState = state
end

-----------------
-- DECISION
----------------

function Start(pAgent, dTime)

	Out:SendAgentState(pAgent, STATE_TutoTest[TutoState+1]); -- 070425 fabien
	
	-- 101,102,203 : catch ball, if has ball move to point 1
	-- 104 : breakthrough
	-- 105 : move to point 2, pass to player
	-- 1091, 1092 : steal fail==> if has the ball, pass

	if In:GetTutoStep()==101 or In:GetTutoStep()==102 or In:GetTutoStep()==203 then
		if bIsClear==false then
			Out:KeyClear(pAgent)		-- clear output queue
			bIsClear = true
		end
		TutoChangeState(STATE_TutoMove)
		if IsAttachBall(pAgent) == true then
			MoveToPointAction(pAgent)
		else
			CatchAction(pAgent)	
		end
		
	elseif In:GetTutoStep()==104 and FrameCountBreak < FRAMECOUNTBREAK_END then
		CurrentPoint = 2		-- init point for next step
		FrameCountBreak = FrameCountBreak + 1
			BreakthroughAction(pAgent)
			TutoChangeState(STATE_TutoBreak)

	elseif In:GetTutoStep()==105 or In:GetTutoStep()==207 or In:GetTutoStep()==1091 or In:GetTutoStep()==1092 then
		if  IsAttachBall(pAgent) then		--[[MoveToPointAction(pAgent)==false and]]
			CurrentPoint = 3
			PassAction(pAgent)
		else
			Out:KeyClear(pAgent)
			stop(pAgent)
		end
	else
		Out:KeyClear(pAgent)
		stop(pAgent)
	end
end

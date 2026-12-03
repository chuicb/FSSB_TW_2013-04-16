
--// TUTO_SCENE_FACEUP
--/*******************
--* 101		1st dialog
--* 202		player can move and faceup. AI char1 moves toward the rim. if collision success, ball falls. if no collision until layup, ai shots (reset position at start)
--* 103		success display
--* 104		fail
--* 105		final success
--* -1
--******************/

---------------
-- INCLUDE
---------------

-- 에이전트 프로파일 포함
--dofile("dreamAI/Script/tuto_profile.lua")	
-- 기본 AI 숫지
--dofile("dreamAI/Script/tuto_const.lua")	
-- 기본 AI 함수
--dofile("dreamAI/Script/tuto_functions.lua")	

In = {}
Out = {}
Adaptor = {}

STATE_TutoStart = 0
STATE_TutoShoot = 1
STATE_TutoMove = 2
STATE_TutoCatch = 2


FrameCountNewDir = 0
FRAMECOUNTNEWDIR_UPDATE = 6

TutoState = STATE_TutoStart

StayPoints = 
{
	SVector(0,0,0),
	SVector(12,0,0),
}

DIST_POINT_MAX = 3.5		-- 2.5
SHOOTCOUNTER_START = 10
nShootCounter =0
-----------------
-- ACTION
----------------


STATE_TutoTest =
{
	"(faceup) Start",	
	"(faceup) Shoot",
	"(faceup) Move",
	"(faceup) Catch",
}

-- move to position, return true if moved, false if close to the point
function MoveToPointAction(pAgent, StayPoint)

	pLoc = In:GetLocation(pAgent)
	NextDir = StayPoint - pLoc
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
	
	EvadeBeak(pAgent, NextDir)
	return true
end

DIST_Evade = 2.0

function EvadeBeak(pAgent, Dir)
	Team = In:GetTeam(pAgent)
	if Team==0 then
		pOppPlayer = In:GetClosestAgentTeam(1, In:GetLocation(pAgent)) -- exception, location 정보 이상, 확인 필요
	else
		pOppPlayer = In:GetClosestAgentTeam(0, In:GetLocation(pAgent))
	end
	pLoc = In:GetLocation(pAgent)
	pOppLoc = In:GetLocation(pOppPlayer)
	
	if In:CheckAgentLocationByLocation(Dir, In:GetLocation(pAgent), pOppPlayer)==true then
		diffVect = pLoc-pOppLoc
		len = diffVect:Length()
		Angle = 0

		if len < DIST_Evade then
			Out:SendKeycode(pAgent, GF_KEYCODE_A, true)
			GenDirKey(pAgent, SVector(0,0,1))	
		end

	end
	
end


function ShootAction(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_D, true)
	Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)
	bHasShot=true
end


function TutoChangeState(state, noChange)		-- test : no use of NoChange
	TutoState = state
end



-----------------
-- DECISION
----------------

function Start(pAgent, dTime)

	Out:SendAgentState(pAgent, STATE_TutoTest[TutoState+1]); -- 070425 fabien

	-- 202 :  moves to the rim. if distance close, shoots
	if In:GetTutoStep()==202 then
		TutoChangeState(STATE_TutoMove)
		nShootCounter = nShootCounter - 1
		if MoveToPointAction(pAgent, StayPoints[2])==false and nShootCounter<0 then
			ShootAction(pAgent)
			nShootCounter = SHOOTCOUNTER_START
		elseif In:GetState(pAgent) == STATE_PIVOT then
			ShootAction(pAgent)
			nShootCounter = SHOOTCOUNTER_START
		end
	--elseif In:GetTutoStep()==103 or In:GetTutoStep()==104 then				-- no return to base point (070711 bug fix)
		--if IsAttachBall(pAgent)==true then
			--MoveToPointAction(pAgent, StayPoints[1])
			--if In:GetState(pAgent) == STATE_PIVOT then
				--ShootAction(pAgent)
			--end
		--else
			--CatchAction(pAgent)
		--end
	else
		stop(pAgent)
	end
end

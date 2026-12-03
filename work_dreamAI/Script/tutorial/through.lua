
--// THROUGH
--* 111		1st dialog, init
--* 1111		1st dialog (2nd part)
--* 112		2nd dialog
--* 213		player move, AI through pass
--* 114		3rd dialog
--* 215		player move, AI and player through pass (5 times)
--* 116		success
--* 117		final success, display
--* -1		final step, go to next scene
--*******************************/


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
STATE_TutoPass = 1
STATE_TutoMove = 2

StayPoints = 
{
	{x=11.2, z=6.5},
	{x=5, z=4.5},
	{x=4, z=0},
	{x=5, z=-4.5},
	{x=11.2, z=-6.5},
}
IntPoints =
{
	{x=11.2, z=0},
	{x=7.5, z=6.5},
	{x=4, z=3.5},
	{x=4, z=-3.5},
	{x=7.5, z=-6.5},
}

CurrentPoint = 1
FrameCount = 0
--HasCalledPass = false
FrameCountNewDir = 0
FrameCountHasBall = 0
FrameCountKeyClear = 0

FRAMECOUNTKEYCLEAR_OK = 100

FRAMECOUNTHASBALL_PASS = 10
FRAMECOUNTNEWDIR_UPDATE = 4
FRAMECOUNT_UPDATE = 0
DIST_POINT_MAX = 0.5

HasChangedPoint = false
HasPassedIntPoint = true
TutoState = STATE_TutoStart

pOppLastLoc = SVector(0,0,0)
DIST_TUTOHASMOVED = 0.1
-----------------
-- ACTION
----------------

function TutoPlayerHasMoved(pAgent)
	-- always team 0 for this tutorial
	pOppPlayer = In:GetAgentByID(1)			-- player's character : id 1
	if pOppPlayer==nil then
		return false
	end
	
	pOppLoc = In:GetLocation(pOppPlayer)
	
	diffVect = pOppLoc - pOppLastLoc
	if diffVect:Length() >= DIST_TUTOHASMOVED then
		pOppLastLoc = pOppLoc
		return true
	end
	return false
end


function ChangePoint(pAgent)
	CurrentPoint = CurrentPoint + 1
	if CurrentPoint > 5 then
		CurrentPoint = 1
	end
	HasChangedPoint = true
	HasPassedIntPoint = false
end

function MoveToIntPointAction(pAgent)
	pLoc = In:GetLocation(pAgent)
	NextDir = SVector(IntPoints[CurrentPoint].x - pLoc:GetX(), 0, IntPoints[CurrentPoint].z - pLoc:GetZ())
	len = NextDir:Length()
	Out:Debug(len)

	if len < DIST_POINT_MAX then
		HasPassedIntPoint = true
		FrameCountNewDir = FRAMECOUNTNEWDIR_UPDATE		-- change immediatly the direction next update
		return false
	end
	
	FrameCountNewDir = FrameCountNewDir + 1
	if FrameCountNewDir < FRAMECOUNTNEWDIR_UPDATE then
		return true
	end
	
	FrameCountNewDir = 0	
	GenDirKey(pAgent, NextDir)	
	return true
end


-- move to position, return true if moved, false if close to the point
function MoveToPointAction(pAgent)
--	FrameCount = FrameCount + 1
	--if FrameCount < FRAMECOUNT_UPDATE then
		--return true
	--end
	--FrameCount = 0

	if HasPassedIntPoint == false then
		MoveToIntPointAction(pAgent)
		return true
	end
	
	pLoc = In:GetLocation(pAgent)
	NextDir = SVector(StayPoints[CurrentPoint].x - pLoc:GetX() , 0, StayPoints[CurrentPoint].z - pLoc:GetZ() )
	len = NextDir:Length()
		
	if len < DIST_POINT_MAX then
		ChangePoint(pAgent)
		FrameCountNewDir = FRAMECOUNTNEWDIR_UPDATE		-- change immediatly the direction next update
		return false
	end
		
	FrameCountNewDir = FrameCountNewDir + 1
	if FrameCountNewDir < FRAMECOUNTNEWDIR_UPDATE then
		return true
	end
	
	FrameCountNewDir = 0	
	GenDirKey(pAgent, NextDir)
	return true
end





function PassAction(pAgent)
		Out:SendKeycode(pAgent, GF_KEYCODE_S, true)
		FrameCountHasBall = 0
end



STATE_TutoTest =
{
	"start",	
	"pass",
	"move",
}

function TutoChangeState(state, noChange)		-- test : no use of NoChange
	TutoState = state
end

-----------------
-- DECISION
----------------

function Start(pAgent, dTime)
	FrameCountKeyClear = FrameCountKeyClear + 1
	if FrameCountKeyClear > FRAMECOUNTKEYCLEAR_OK then
		FrameCountKeyClear = 0
		Out:KeyClear(pAgent)
		stop(pAgent)
	end
	
	Out:SendAgentState(pAgent, STATE_TutoTest[TutoState+1]); -- 070425 fabien
	
	if In:GetTutoStep()==213 or In:GetTutoStep()==215 or In:GetTutoStep() == 116 or In:GetTutoStep() == 114 then
		MoveC(pAgent)
		TutoChangeState(STATE_TutoMove)
	elseif In:GetTutoStep()== 111 then
		TutoPlayerHasMoved(pAgent)		-- init player's position
	else
		stop(pAgent)
	end
end


function MoveC(pAgent)

	MoveToPointAction(pAgent)
	bHasMoved = TutoPlayerHasMoved(pAgent)
	
	if IsAttachBall(pAgent) == true then
		FrameCountHasBall = FrameCountHasBall + 1
		if FrameCountHasBall > FRAMECOUNTHASBALL_PASS and bHasMoved then		-- through pass : player has to move
			PassAction(pAgent)
		end
		return true
	end
	return false
end

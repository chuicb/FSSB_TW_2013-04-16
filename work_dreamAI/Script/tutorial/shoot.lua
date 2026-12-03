
--// TUTO_SCENE_SHOOT :
--/*****************************
--* 101		1st dialog, init
--* 102		pass, 1st dialog end
--* 203		player shoots (3 times), AI don't move
--* 1041		2nd dialog		
--* 1042		2nd dialog alternative (비정상적인)
--* 1043		2nd dialog alternative (먼 거리)
--* 105		3rd dialog, AI moves
--* 206		player shoot and pass (can only shoot if nice pass), AI moves
--* 1071		4th dialog		
--* 1072		4th dialog alternative (비정상적인)
--* 1073		4th dialog alternative (먼 거리)
--* 108		success, disp
--* -1		final step, go to next scene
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
--FrameCountHasBall = 0

--FRAMECOUNTHASBALL_PASS = 10
FRAMECOUNTNEWDIR_UPDATE = 6
FRAMECOUNT_UPDATE = 0
DIST_POINT_MAX = 0.5

HasChangedPoint = false
HasPassedIntPoint = true
TutoState = STATE_TutoStart

--pOppLastLoc = SVector(0,0,0)
--DIST_TUTOHASMOVED = 0.1
-----------------
-- ACTION
----------------

--function TutoPlayerHasMoved(pAgent)
	-- always team 0 for this tutorial
	--pOppPlayer = In:GetAgentByID(1)			-- player's character : id 1
	--if pOppPlayer==nil then
	--	return false
	--end
	
	--pOppLoc = In:GetLocation(pOppPlayer)
	
	--diffVect = pOppLoc - pOppLastLoc
	--if diffVect:Length() >= DIST_TUTOHASMOVED then
	--	pOppLastLoc = pOppLoc
	--	return true
	--end
	--return false
--end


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
		--FrameCountHasBall = 0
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

	Out:SendAgentState(pAgent, STATE_TutoTest[TutoState+1]); -- 070425 fabien
	Out:Debug(0)
	-- 105, 1071, 1072, 1073 : ai moves
	--206 : ai char moves and pass
	-- 102, 203 : ai char pass
	nStep = In:GetTutoStep()
	if nStep==105 or nStep==1071 or nStep==1072 or nStep==1073 then		
		MoveToPointAction(pAgent)
		TutoChangeState(STATE_TutoMove)
		
	elseif nStep==206 then
	Out:Debug(2)
		TutoChangeState(STATE_TutoMove)
		MoveToPointAction(pAgent)
		if IsAttachBall(pAgent)==true then
			TutoChangeState(STATE_TutoPass)
			PassAction(pAgent)
		end
	elseif nStep==102 then
		if IsAttachBall(pAgent)==true then
			TutoChangeState(STATE_TutoPass)
			PassAction(pAgent)
		elseif In:GetBallState()==BALLSTATE_LOSE then
			CatchAction(pAgent)
		else
			stop(pAgent)
			Out:KeyClear(pAgent)
		end
	elseif nStep==203 then
		if IsAttachBall(pAgent)==true then
			TutoChangeState(STATE_TutoPass)
			PassAction(pAgent)
		else
			stop(pAgent)
			Out:KeyClear(pAgent)
		end
	else
		stop(pAgent)
	end
end

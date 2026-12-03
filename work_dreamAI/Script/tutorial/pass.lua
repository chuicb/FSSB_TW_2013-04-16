-- TUTO_SCENE_TEST
--// TUTO_SCENE_TEST
--/******************************
--* 101		init, first dialog
--* 102		2nd dialog, NPC moves to the ball
--* 103		3rd dialog, NPC shoots the ball
--* 204		player can move (goal : catch the ball)
--* 105		4th dialog
--* 206		player can move (goal : pass the ball to the AI char)
--* 107		pass success, NPC shoots the ball
--* 108		final success, display success (after time go to -1)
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

StayPoints = 
{
	SVector(11.2, 0, 6.5),
	SVector(5, 0, 4.5),
	SVector(4, 0, 0),
	SVector(5, 0, -4.5),
	SVector(11.2, 0, -6.5),
}
IntPoints =
{
	SVector(11.2, 0, 0),
	SVector(7.5, 0, 6.5),
	SVector(4, 0, 3.5),
	SVector(4, 0, -3.5),
	SVector(7.5, 0, -6.5),
}

CurrentPoint = 1
--FrameCount = 0
FrameCountNewDir = 0

HasChangedPoint = false
HasPassedIntPoint = true
bHasShot = false
--HasCalledPass = false

FRAMECOUNTNEWDIR_UPDATE = 6
--FRAMECOUNT_UPDATE = 0
DIST_POINT_MAX = 0.5
-----------------
-- ACTION
----------------

function CallPass(pAgent)
	if IsAttachBall(pAgent) == false then
		Out:SendKeycode(pAgent, GF_KEYCODE_S, true)
	--HasCalledPass = true
	end
end

function ChangePoint(pAgent)
	CurrentPoint = CurrentPoint + 1
	if CurrentPoint > 5 then
		CurrentPoint = 1
	end
	HasChangedPoint = true
	HasPassedIntPoint = false
end

function FrameGenDirKey(pAgent, NextDir)
	FrameCountNewDir = FrameCountNewDir + 1
	if FrameCountNewDir < FRAMECOUNTNEWDIR_UPDATE then
		return true
	end
	
	FrameCountNewDir = 0
	GenDirKey(pAgent, NextDir)		-- test
	return true
end


function MoveToIntPointAction(pAgent)
	pLoc = In:GetLocation(pAgent)
	NextDir = IntPoints[CurrentPoint] - pLoc
	--NextDir = SVector(IntPoints[CurrentPoint].x - pLoc:GetX(), 0, IntPoints[CurrentPoint].z - pLoc:GetZ())
	len = NextDir:Length()

	if len < DIST_POINT_MAX then
		HasPassedIntPoint = true
		FrameCountNewDir = FRAMECOUNTNEWDIR_UPDATE		-- change immediatly the direction next update
		return false
	end

	FrameGenDirKey(pAgent, NextDir)
	return true
end

-- move to position, return true if moved, false if close to the point
function MoveToPointAction(pAgent)
	
	pLoc = In:GetLocation(pAgent)
	NextDir = StayPoints[CurrentPoint] - pLoc
	len = NextDir:Length()
	Out:Debug(len)
	
	--FrameCount = FrameCount + 1
	--if FrameCount < FRAMECOUNT_UPDATE then
		--return true
	--end
	--FrameCount = 0

	
	if HasPassedIntPoint == false then
		MoveToIntPointAction(pAgent)
		return true
	end

	if len < DIST_POINT_MAX then
		Out:KeyClear(pAgent)
		stop(pAgent)
		FrameCountNewDir = FRAMECOUNTNEWDIR_UPDATE		-- change immediatly the direction next update
		bHasShot=false 
		return false
	end	
		
	--if len < DIST_POINT_MAX then
		--stop(pAgent)
		--return false
	--end
	
	FrameGenDirKey(pAgent, NextDir)
	return true
end

function MoveToShootTuto(pAgent)
	pLoc = In:GetLocation(pAgent)
	dX = pLoc:GetX()  - pLoc:GetX() 	-- TEST
	dZ = pLoc:GetZ()  - pLoc:GetZ() 	-- TEST

	len = math.sqrt(math.pow(dX, 2) + math.pow(dZ, 2))
	if len < DIST_POINT_MAX then
		return false
	end
	
	NextDir= SVector(dX,0,dZ)
	GenDirKey(pAgent, NextDir)			-- test
	return true
end

function ShootAction(pAgent)
	-- stop agent and check ball
	stop(pAgent)
		
	if IsAttachBall(pAgent)~=true then
		return
	end
		
	Loc = In:GetLocation(pAgent)
	
	if In:GetState(pAgent)<11 or In:GetState(pAgent)>15 then
		Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false)
		pAgent:SetOldDirKeyCode( GF_KEYCODE_NONE)
		if Loc:GetX() > Dist_RimToShoot() then			--X_NearRim 
			Out:SendKeycode(pAgent, GF_KEYCODE_UP, true) -- 정면 슛 쏘게
			pAgent:SetOldDirKeyCode( GF_KEYCODE_UP) 
		else
			if Loc:GetZ() < 0. then -- bhcho 070510 : 에러 수정
				Out:SendKeycode(pAgent, GF_KEYCODE_LEFT, true) -- 정면 슛 쏘게
				pAgent:SetOldDirKeyCode( GF_KEYCODE_LEFT) 
			else
				Out:SendKeycode(pAgent, GF_KEYCODE_RIGHT, true) -- 정면 슛 쏘게
				pAgent:SetOldDirKeyCode( GF_KEYCODE_RIGHT)
			end
		end
		Out:SendKeycode(pAgent, GF_KEYCODE_D, true)
		Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)
	end
end

function CatchAction(pAgent)
	NextDir = In:GetBallLocation() - In:GetLocation(pAgent)
	GenDirKey(pAgent, NextDir)
end


STATE_TutoStart = 0
STATE_TutoCatch = 1
STATE_TutoShoot = 2
STATE_TutoMove = 3

STATE_TutoTest =
{
	"start",	
	"catch",
	"shoot",
	"move",
}

TutoState = STATE_TutoStart

function TutoChangeState(state, noChange)		-- test : no use of NoChange
	TutoState = state
end

-----------------
-- DECISION
----------------



function Start(pAgent, dTime)
	Out:SendAgentState(pAgent, STATE_TutoTest[TutoState+1]); -- 070425 fabien
	
	if In:GetTutoStep()==105 or In:GetTutoStep()==206 or In:GetTutoStep()==2061 or In:GetTutoStep()==107 then
		MoveToPointAction(pAgent)
		HasChangedPoint = false

		if IsAttachBall(pAgent) and bHasShot==false then
			Shoot(pAgent)
			ChangePoint(pAgent)
		end
		
	elseif In:GetTutoStep()==102 then
		--Out:Debug(1112)
		--if TutoState==STATE_TutoCatch then
			--Out:Debug(1113)
		if IsAttachBall(pAgent)==false and bHasShot==false then
			Catch(pAgent)
		--else
			TutoChangeState(STATE_TutoCatch, 0)
		--end		
		
	--elseif In:GetTutoStep()==103 then
		--if TutoState==STATE_TutoShoot then
		elseif IsAttachBall(pAgent) and bHasShot==false then
			Shoot(pAgent)
		--else
			TutoChangeState(STATE_TutoShoot, 0)
		--end
		else
			stop(pAgent)
		end
		
	else
		stop(pAgent)
	end
end


function Shoot(pAgent)
	if MoveToShootTuto(pAgent)==false then
		ShootAction(pAgent)
		bHasShot = true
	end
	return false
end


function Catch(pAgent)
	if IsAttachBall(pAgent) then
		stop(pAgent)
	else
		CatchAction(pAgent)
	end
	return false
end

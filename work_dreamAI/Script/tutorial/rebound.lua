
--// TUTO_SCENE_REBOUND
--/*****************
--* 101		1st dialog
--* 202		AI char waits for ball, moves, then shoots, user rebound (if success go to 103), else stay here
--* 103		display success, increment success count, go to final success step (10 times)
--* 104		success display
--* -1		final step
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


FrameCountNewDir = 0
FrameCountHasBall = 0
FRAMECOUNTNEWDIR_UPDATE = 6
FRAMECOUNTHASBALL_SHOOT = 3

TutoState = STATE_TutoStart

X_Bottom = 3.0
X_Top = 11.0
Z_Left = -7.0
Z_Right = 7.0
DISTRIM_MIN = 4.0
DISTRIM_MAX = 9.0

PROBSHOOT_MIN = 0
PROBSHOOT_MAX = 30
-----------------
-- ACTION
----------------


STATE_TutoTest =
{
	"(rebound) Start",	
	"(rebound) Shoot",
	"(rebound) Move",
}

function TutoMoveRandom(pAgent)
	FrameCountNewDir = FrameCountNewDir + 1
	pLoc = In:GetLocation(pAgent)
	
	dX = math.random(X_Bottom - pLoc:GetX(), X_Top - pLoc:GetX())
	dZ = math.random(Z_Left - pLoc:GetZ(), Z_Right - pLoc:GetZ())
	NextDir = SVector(dX, 0, dZ)
	
	-- avoid going to close or to far from the rim
	distRim = SVector(12,0,0) - pLoc
	if distRim:Length() < DISTRIM_MIN then
		NextDir = SVector(-distRim:GetX(), 0, -distRim:GetZ())
	elseif distRim:Length() > DISTRIM_MAX  then
		NextDir = SVector(distRim:GetX(), 0, distRim:GetZ())
	end
	
	if FrameCountNewDir > FRAMECOUNTNEWDIR_UPDATE then
		FrameCountNewDir = 0
		GenDirKey(pAgent, NextDir)
	end
end

function ShootAction(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_D, true)
	Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)
end



function TutoChangeState(state, noChange)		-- test : no use of NoChange
	TutoState = state
end

-----------------
-- DECISION
----------------

function Start(pAgent, dTime)

	Out:SendAgentState(pAgent, STATE_TutoTest[TutoState+1]); -- 070425 fabien

	-- 202 : move randomly. if has ball, shoots after some time. 
	-- 103 : move randomly, no shoot
	if In:GetTutoStep()==202 then
		TutoChangeState(STATE_TutoMove)
		TutoMoveRandom(pAgent)
		if IsAttachBall(pAgent)==true then
			FrameCountHasBall = FrameCountHasBall + 1
			Out:Debug(1)
			if FrameCountHasBall > FRAMECOUNTHASBALL_SHOOT and In:GetShootProb(pAgent) > PROBSHOOT_MIN  and In:GetShootProb(pAgent) < PROBSHOOT_MAX then
				Out:Debug(2)
				ShootAction(pAgent)
				FrameCountHasBall = 0
			end
		end
	elseif In:GetTutoStep()==103 or In:GetTutoStep()==104 then
		TutoMoveRandom(pAgent)
	else
		Out:KeyClear(pAgent)
		stop(pAgent)
	end
end

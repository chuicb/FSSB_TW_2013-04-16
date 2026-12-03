--// TUTO_SCENE_STEAL :
--/******************************
--* 101		1st dialog
--* 102		2nd dialog, AI steals ball and run
--* 203		player can move and steal, AI runs, player steal (if 1 success : 104, if 2 success : 105, if 3 success : 106)
--* 104		3rd dialog, player can move, AI steals again
--* 1041		3rd dialog end, 203 again
--* 105		4th dialog, AI steals again, player can move
--* 106		final success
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

In = {}
Out = {}
Adaptor = {}

STATE_TutoStart = 0
STATE_TutoCatch = 1
STATE_TutoRun = 2
STATE_TutoSteal = 3

DISTANCE_STEAL = 1

FrameCountRun = 0
FRAMECOUNTRUN_UPDATE = 4

TutoState = STATE_TutoStart

STATE_TutoTest =
{
	"(steal) start",	
	"(steal) catch",
	"(steal) run",
	"(steal) steal",
}

-----------------
-- ACTION
----------------


function RunAction(pAgent)

	FrameCountRun = FrameCountRun - 1		-- iterate recent change counter
	Out:Debug(FrameCountRun)
	if FrameCountRun > 0 then			-- if recent change don't update
	Out:Debug(3)
		return false
	end
	Out:Debug(2)
	-- AI always team 1 in this tuto
	pOppPlayer = In:GetClosestAgentTeam(0, In:GetLocation(pAgent))
	aLoc = In:GetLocation(pAgent)
	oLoc = In:GetLocation(pOppPlayer)
	diff = oLoc - aLoc
	
	runX = - diff:GetX()
	runZ = - diff:GetZ()
	
	if aLoc:GetX() > 10 or aLoc:GetX() < 2 then
			runZ = runX
			runX = - runX
	end
	if aLoc:GetZ() > 5 or aLoc:GetZ() < -5 then
			runX = runZ
			runZ = - runZ
	end
	
	vecRun = SVector(math.random(-1,2) * runX, 0, math.random(-1,2) * runZ)	
	GenDirKey(pAgent, vecRun)
	EvadeMove(pAgent, vecRun)
	
	FrameCountRun = FRAMECOUNTRUN_UPDATE	
end


function CatchAction(pAgent)
	NextDir = In:GetBallLocation() - In:GetLocation(pAgent)
	GenDirKey(pAgent, NextDir)
	EvadeMove(pAgent, NextDir)
end


function StealAction(pAgent)
	-- AI always team 1 in this tuto
	pOppPlayer = In:GetClosestAgentTeam(0, In:GetLocation(pAgent))
	
	aLoc = In:GetLocation(pAgent)
	oLoc = In:GetLocation(pOppPlayer)
	diff = oLoc-aLoc

	GenDirKey(pAgent, diff)
	
	if diff:Length() < DISTANCE_STEAL then
		Out:SendKeycode(pAgent, GF_KEYCODE_S, true)
	end
end

function CatchAction(pAgent)
	NextDir = In:GetBallLocation() - In:GetLocation(pAgent)
	GenDirKey(pAgent, NextDir)
	
	EvadeMove(pAgent, NextDir)
end


function TutoChangeState(state, noChange)		-- test : no use of NoChange
	TutoState = state
end



-----------------
-- DECISION
----------------

function Start(pAgent, dTime)
	Out:SendAgentState(pAgent, STATE_TutoTest[TutoState+1]); -- 070425 fabien
	
	-- 102, 203, 104, 1041, 105 : steals and run
	if In:GetTutoStep()~=101 and In:GetTutoStep()~=106 then
		if IsAttachBall(pAgent) == true then
			TutoChangeState(STATE_TutoRun)
			RunAction(pAgent)
		elseif In:GetBallState()~=BALLSTATE_LOSE then
			TutoChangeState(STATE_TutoSteal)	
			StealAction(pAgent)	
		else
			CatchAction(pAgent)
		end
	
	else
		stop(pAgent)
	end
end

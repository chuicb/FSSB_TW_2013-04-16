--// TUTO_SCENE_BLOCK
--/******************
--* 101		1st dialog
--* 202		player can move and block, AI char1 pass to AI char2, AI char2 shots
--* 103		display success, player can move and pass. if 5 times 105, else if AI char1 receive the ball, go back to 202.
--* 104		fail, player can move and pass. if AI char1 receive the ball, go back to 202.
--* 105		2nd dialog
--* 206		player can move and block, AI char pass the ball, AI char 2 moves random, shoot fake and pass or shoot (depends on distance and pass count)
--* 107		display success, player can move and pass. if 5 times 109, else if AI char1 receive the ball, go back to 206.
--* 108		fail, player can move and pass. if AI char1 receive the ball, go back to 206.
--* 109		final success
--* -1		final step
--*******************/

--// TUTO_SCENE_BLOCK
--/******************
--* 101		1st dialog
--* 202		player can move and block, AI char1 pass to AI char2, AI char2 shots or fake+pass (random). 0.5 secs after shoot start : go to success/fail
--* 103		display success, player can't move. at the end, reset and 202. After 5 times, go to 105
--* 104		display fail, player can't move. at the end, reset and 202
--* 105		final success
--* -1		final step
--*******************/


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
STATE_TutoShoot = 2
STATE_TutoRandom = 2


TutoState = STATE_TutoStart

--bHasShot = false
nCountShoot = 0
COUNTSHOOT_OK = 30

-- for move
FrameCountNewDir = 0
FRAMECOUNTNEWDIR_UPDATE = 6
DIST_POINT_MAX = 0.6

-- for random move
X_Bottom = 3.0
X_Top = 11.0
Z_Left = -7.0
Z_Right = 7.0
DISTRIM_MIN = 2.5
DISTRIM_MAX = 10.0



nShootFrame = -1
STEP_SHOOT = 1

-- nRandomFake = -1		-- 070706 fabien no fake no pass version
-----------------
-- ACTION
----------------

STATE_TutoTest =
{
	"(block) Start",	
	"(block) Shoot",
	"(block) Pass",
	"(block) Random",
}


function TutoChangeState(state, noChange)		-- test : no use of NoChange
	TutoState = state
end

function ShootAction(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_D, true)
	Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)
	--nCountShoot = 0
end

-- move to position, return true if moved, false if close to the point
function MoveToPointAction(pAgent, StayPoint)
	pLoc = In:GetLocation(pAgent)
	NextDir = StayPoint - pLoc
	len = NextDir:Length()

	if len < DIST_POINT_MAX then
		--Out:Debug(len )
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
end



_=[[function DecideFakeShoot(pAgent)				-- 070706 fabien no fake no pass version
	nRand = 40
	
	-- decide
	if nRandomFake <= nRand then
		return true
	end
	
	return false
end]]




-----------------
-- DECISION
----------------

function Start(pAgent, dTime)

	Out:SendAgentState(pAgent, STATE_TutoTest[TutoState+1]); -- 070425 fabien
	
	-- 202, : if has ball, pass
	if In:GetIsMyID(pAgent)==2 then
		if In:GetTutoStep()==202 then
			TutoChangeState(STATE_TutoPass)
			if IsAttachBall(pAgent)==true then
				PassAction(pAgent)
			else
				Out:KeyClear(pAgent)
				stop(pAgent)
			end
			
		else
			Out:KeyClear(pAgent)
			stop(pAgent)
		end
	
	-- 103, 104 : go back to the original location
	-- 202 : if has ball, getProbability(countPass) ==> randomly shoot fake and pass, or shoot.
	elseif In:GetIsMyID(pAgent)==4 then
			
		if In:GetTutoStep()==104 or In:GetTutoStep()==103 then
			MoveToPointAction(pAgent, SVector(7,0,-2.5))
			nShootFrame = 0
			--nRandomFake = -1						-- 070706 fabien no fake no pass version
			nCountShoot = 0
		
		elseif In:GetTutoStep()==202 then
		
			_=[[if (nRandomFake == -1) then
				TutoChangeState(STATE_TutoShoot)
				nRandomFake = math.random(0,100)
				--Out:Debug(nRandomFake)
				Out:KeyClear(pAgent)
				stop(pAgent)
			end]]		-- 070706 fabien no fake no pass version
			
			-- get proba, randomly shoot fake and pass or shoot
			if IsAttachBall(pAgent)==true then
				if nShootFrame < STEP_SHOOT then
					nCountShoot = nCountShoot + math.random(2,3)
					if nCountShoot > COUNTSHOOT_OK then			
						ShootAction(pAgent)
						nShootFrame = nShootFrame + 1
					end
				--elseif DecideFakeShoot(pAgent)==true then		-- 070706 fabien no fake no pass version
				--	Out:KeyClear(pAgent)					--
				--	PassAction(pAgent)					--
				end
			else
				--nRandomFake = -1						-- 070706 fabien no fake no pass version
				nShootFrame = 0
				nCountShoot = 0
				stop(pAgent)
			end
		
		else
			Out:KeyClear(pAgent)
			nShootFrame = 0
			stop(pAgent)
		end	
	end
end

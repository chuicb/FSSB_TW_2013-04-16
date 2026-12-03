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

bHasShot = false
nCountShoot = 0
COUNTSHOOT_OK = 30
--nPassCount = 0						-- 070706 fabien no fake no pass version

-- for move
FrameCountNewDir = 0
FRAMECOUNTNEWDIR_UPDATE = 6
DIST_POINT_MAX = 0.3

-- for random move
X_Bottom = 3.0
X_Top = 11.0
Z_Left = -7.0
Z_Right = 7.0
DISTRIM_MIN = 2.5
DISTRIM_MAX = 10.0

DIST_DANGER_MAX = 0.6
-----------------
-- ACTION
----------------

STATE_TutoTest =
{
	"(interrupt) Start",	
	"(interrupt) Shoot",
	"(interrupt) Pass",
	"(interrupt) Random",
}


function TutoChangeState(state, noChange)		-- test : no use of NoChange
	TutoState = state
end

function ShootAction(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_D, true)
	Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)
	bHasShot=true
end


-- move randomly (AI char2, 2nd part of tutorial - 206)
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

-- 070706 fabien no fake no pass version
_=[[function DecideFakeShoot(pAgent)			
	nRand = 0
	
	-- get proba from pass count
	if nPassCount== 0 then
		nRand = 70
	elseif nPassCount== 1 then
		nRand = 50
	elseif nPassCount== 2 then
		nRand = 20
	end
	
	-- check distance with player
	pOppPlayer = In:GetAgentByID(1)			-- player's character : id 1
	if pOppPlayer~=nil then
		diff = In:GetLocation(pOppPlayer) - In:GetLocation(pAgent)
		if diff:Length() <= DIST_DANGER_MAX then
		nRand = nRand - 20
		end
	end
	
	-- decide
	if math.random(0,100) <= nRand then
		return true
	end
	
	return false
end]]

--function ShootFakeAction(pAgent)						-- 070706 fabien no fake no pass version
--	Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)		--
--	bHasShot=true								--
--end											-


function PassAction(pAgent)
		Out:SendKeycode(pAgent, GF_KEYCODE_S, true)
end

-----------------
-- DECISION
----------------

function Start(pAgent, dTime)

	Out:SendAgentState(pAgent, STATE_TutoTest[TutoState+1]); -- 070425 fabien
	
	-- 202 : if has ball, pass
	if In:GetIsMyID(pAgent)==2 then
		if In:GetTutoStep()==202 then
			TutoChangeState(STATE_TutoPass)
			if IsAttachBall(pAgent)==true then
				nCountShoot = nCountShoot + math.random(1,2)
				if nCountShoot > COUNTSHOOT_OK then
					PassAction(pAgent)
					nCountShoot = 0
				end
			else
				stop(pAgent)
			end
			
		else
			stop(pAgent)
		end

	-- 202 : if has ball, getProbability(countPass) ==> randomly shoot fake and pass, or shoot. If doesn't have ball, move randomly
	elseif In:GetIsMyID(pAgent)==4 then
		if In:GetTutoStep()==202 then
			TutoChangeState(STATE_TutoRandom)
			-- get proba, randomly shoot fake and pass or shoot
			if IsAttachBall(pAgent)==true and bHasShot==false then
				nCountShoot = nCountShoot + math.random(2,3)
				if nCountShoot > COUNTSHOOT_OK then
--					if DecideFakeShoot(pAgent)==true  then			-- 070706 fabien no fake no pass version
--						ShootFakeAction(pAgent)				--
--						PassAction(pAgent)					--
--						nPassCount = nPassCount + 1				--
--						nCountShoot = 0						--
--					else									--
						ShootAction(pAgent)
						nCountShoot = 0
--					end									-- 070706 fabien no fake no pass version
				else
					TutoMoveRandom(pAgent)
				end			
			-- move randomly
			else
				bHasShot=false
				TutoMoveRandom(pAgent)
			end
		
		else
--			nPassCount = 0									-- 070706 fabien no fake no pass version

			if IsAttachBall(pAgent) then
				ShootAction(pAgent)
			end
			bHasShot=false
			stop(pAgent)
		end	
	end
end

--// TUTO_SCENE_SCREEN
--/*********************
--* 101		1st dialog
--* 202		user can shoot, ai char2 blocks the shoot (shoot fail)
--* 103		2nd dialog, ai char1 catch the ball and gives to user
--* 204		ai char1 moves to point 1 and screen, user can shoot, ai char2 tries to move for block	(shoot success)
--* 105		3rd dialog, ai char1 catches the ball
--* 106		4th dialog
--* 207		player can move, has to screen to the right position, ai char2 moves toward the shooter (not to close, to let the player get a right place).. (if screen at right position), ai char1 shoots, ai char2 tries to block (shoot success)
--* 108		success display
--* -1		final step
--*************************/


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
DIST_Evade = 1.0


In = {}
Out = {}
Adaptor = {}

STATE_TutoStart = 0
STATE_TutoCatch = 1
STATE_TutoScreen = 2
STATE_TutoBlock = 3

TutoState = STATE_TutoStart

STATE_TutoTest =
{
	"(screen) start",	
	"(screen) catch",
	"(screen) screen",
	"(screen) block",
}

StayPointsA = 
{
	SVector(6,0,0),
	SVector(6,0,-3),
	SVector(8,0,-5),
	SVector(11,0,-5),
}
STANDPOINTS_COUNT = 4

StayPointsB = 
{
	SVector(7.1,0,-1.9),
	SVector(7.5,0,1),
	SVector(6,0,-3),
}

FRAMECOUNTNEWDIR_UPDATE = 6
DIST_POINT_MAX = 0.2
FrameCountNewDir = 0


TimerBlock = 0
TIMERBLOCK_OK = 0.05
bHasBlocked = false

DIST_NOMARK_OK = 2.5
bIsShooting = false
nCurPoint = 1
-----------------
-- ACTION
----------------

function PassAction(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_S, true)
end

function CatchAction(pAgent)
	NextDir = In:GetBallLocation() - In:GetLocation(pAgent)
	GenDirKey(pAgent, NextDir)
end

function BlockAction(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)
	bHasBlocked = true
end

function ScreenAction(pAgent)
	if pAgent:GetbIsWPressed()==false then
		Out:SendKeycode(pAgent, GF_KEYCODE_W, true)
		pAgent:SetbIsWPressed(true)
	end
end

function ShootAction(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_D, true)
	Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)
end



-- move to position, return true if moved, false if close to the point
function MoveToPointAction(pAgent, StayPoint)

	pLoc = In:GetLocation(pAgent)
	NextDir = StayPoint - pLoc
	len = NextDir:Length()
	Out:Debug(len)
		
	if len < DIST_POINT_MAX then
		Out:KeyClear(pAgent)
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


function TutoIsPlayerScreen()
--Out:Debug(231)
	-- get player's coordinate
	pOppPlayer = In:GetAgentByID(1)			-- player's character : id 1
	if pOppPlayer==nil then
		return false
	end
--Out:Debug(232)
	-- if player state not screen return false
	if In:GetState(pOppPlayer)~= STATE_SCREEN then
	--Out:Debug(2321)
		return false
	end
	--Out:Debug(233)
	return true
end





function TutoChangeState(state, noChange)		-- test : no use of NoChange
	TutoState = state
end

function HasToShoot(pAgent)
	Out:Debug(21)
	
	-- If arrives to last point, true
	pLoc = In:GetLocation(pAgent)
	NextDir = StayPointsA[STANDPOINTS_COUNT] - pLoc			-- check last point in staypoints
	len = NextDir:Length()
	if len < DIST_POINT_MAX then
		return true
	end	
	--Out:Debug(22)
	-- get opponent distance
	pOppPlayer = In:GetAgentByID(4)			--  AI 2 id : 4
	if pOppPlayer==nil then
		return false
	end
	diff = In:GetLocation(pOppPlayer) - pLoc
	len = diff:Length()

	-- if player screen and AI char2 is far enough, true. 
	if IsAttachBall(pAgent) and TutoIsPlayerScreen() and len > DIST_NOMARK_OK then
		return true
	end
	
	return false
end

-----------------
-- DECISION
----------------

function Start(pAgent, dTime)
	Out:SendAgentState(pAgent, STATE_TutoTest[TutoState+1]); 
	
	-- AI char 1 (id 2)
	-- 103 catch the ball, pass, moves to point 2, screen
	-- 204 : screen
	-- 206 follow the standpointsA path, if player screen and AI char2 is far enough, shoot. If arrives to last point, shoot
	-- 107 stop moving
	if In:GetIsMyID(pAgent)==2 then	
		if In:GetTutoStep()==103  then
			TutoChangeState(STATE_TutoScreen)
			if IsAttachBall(pAgent) == true then
				PassAction(pAgent)
			elseif In:GetBallState()== BALLSTATE_LOSE then
				CatchAction(pAgent)	
			else
				if MoveToPointAction(pAgent, SVector(7,0,-1.5))==false then
					ScreenAction(pAgent)
				end
			end
			
		elseif In:GetTutoStep()==204 then
			--if MoveToPointAction(pAgent, SVector(7,0,-1.5))==false then
				ScreenAction(pAgent)
			--end
			
		elseif In:GetTutoStep()==105 then
			Out:SendKeycode(pAgent, GF_KEYCODE_S, false)
			stop(pAgent)
			
		elseif In:GetTutoStep()==206 then
			-- if is shooting, go on shoot. Else, check if should shoot or not

			if bIsShooting or HasToShoot(pAgent) then
				bIsShooting = true
				-- shoot
				ShootAction(pAgent)
			elseif MoveToPointAction(pAgent, StayPointsA[nCurPoint])==false and nCurPoint<STANDPOINTS_COUNT then
				nCurPoint = nCurPoint + 1
			end			
			
		else
			nCurPoint = 1
			bIsShooting = false
			stop(pAgent)
		end

	-- AI char 2 (id 4)
	-- 101 comes close to the player (point 1)
	-- 202 blocks
	-- 103, gets away (point 2)
	-- 204 comes close to the player (point 1), blocks
	-- 206  follows AI char 1, blocks if shoot
	elseif In:GetIsMyID(pAgent)==4 then
		if In:GetTutoStep()==101 then
			bHasBlocked = false
			TimerBlock = 0
			MoveToPointAction(pAgent, StayPointsB[1])
			
		elseif In:GetTutoStep()==202 or In:GetTutoStep()==204 then
			if MoveToPointAction(pAgent, SVector(7,0,-1.3))== false then
				pOppPlayer = In:GetAgentByID(1)			-- player's character : id 1
				if pOppPlayer~=nil and In:GetState(pOppPlayer)== STATE_SHOOT and bHasBlocked == false then
					TimerBlock = TimerBlock + dTime
					if TimerBlock >= TIMERBLOCK_OK then
						BlockAction(pAgent)
					end
				end
			end
			
		elseif In:GetTutoStep()==103  then
			bHasBlocked = false
			TimerBlock = 0
			if IsAttachBall(pAgent)==true then		-- bug fix : if AI char 2 catch the ball, throw it
				ShootAction(pAgent)
			end
			MoveToPointAction(pAgent, StayPointsB[2])

		elseif In:GetTutoStep()==105 then
			stop(pAgent)
			
		elseif In:GetTutoStep()==206 then
			-- blocks if needed
			pOppPlayer = In:GetAgentByID(2)			-- AI char1  ID 
			if pOppPlayer~=nil and In:GetState(pOppPlayer)== STATE_SHOOT and bHasBlocked == false then
				TimerBlock = TimerBlock + dTime
				if TimerBlock >= TIMERBLOCK_OK then
					BlockAction(pAgent)
				end
			-- else follow
			else
				vecDiff = In:GetLocation(pOppPlayer) - In:GetLocation(pAgent)
				if vecDiff:Length() > 0.5 then
					GenDirKey(pAgent,vecDiff)
				end
				--EvadeMove(pAgent)
				--MoveToPointAction(pAgent, In:GetLocation(pOppPlayer))
			end
			
		else
			stop(pAgent)
		end
	end

end

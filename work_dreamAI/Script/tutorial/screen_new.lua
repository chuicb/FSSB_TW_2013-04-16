--// TUTO_SCENE_SCREEN_NEW
--/*********************
--* 101, 1011		1st dialog, AI 1 has ball, AI char 2 comes close --> AI1 shoots, AI2 blocks the shoot (shoot fail)
--* 102		2nd dialog
--* 203		reset positions, player can move, has to screen, ai char2 moves toward the shooter, ai char1 run through a path (script).
--			(If screen and no mark) AI1 shoot, success
--			(After time) fail
--* 104		fail explain, go back to 206
--* 105		success display
--* -1		final step
--*************************/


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
	SVector(8,0,0),
	SVector(8,0,3),
	SVector(6,0,3),
	SVector(5,0,1),
	SVector(6,0,-3),
	SVector(8,0,-5),
	SVector(11,0,-5),
}
STANDPOINTS_COUNT = 7

--StayPointsB = 
--{
--	SVector(7.1,0,-1.9),
--	SVector(7.5,0,1),
--	SVector(6,0,-3),
--}

FRAMECOUNTNEWDIR_UPDATE = 6
DIST_POINT_MAX = 0.4
FrameCountNewDir = 0

--TimerShoot = 0.0
--TIMERSHOOT_OK = 0.0			--  delay in the shoot for step 1011
--TimerBlock = 0
--TIMERBLOCK_OK = 0.0	--0.03
bHasBlocked = false
bHasShot = false

DIST_NOMARK_OK = 2.5
bIsShooting = false
nCurPoint = 1

DIST_MARK_MAX = 2.0		-- 071031 : distance to mark for AI character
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

	pOppPlayer = In:GetAgentByID(4)			--  AI 2 id : 4
	pPlayer = In:GetAgentByID(1)			-- player
	if pOppPlayer==nil or pPlayer==nil  then
		return false
	end

	pLoc = In:GetLocation(pAgent)
	pOppLoc = In:GetLocation(pOppPlayer)
	pPlayerLoc = In:GetLocation(pPlayer)

	-- get needed distances
	diff1to2 = pOppLoc - pLoc
	diff1toP = pPlayerLoc - pLoc
	diff2toP = pPlayerLoc - pOppLoc
	len1to2 = diff1to2:Length()
	len1toP = diff1toP:Length()
	len2toP = diff2toP:Length()

	-- if player screen + AI char2 far enough + player between AI 1 and 2 (AI1-P < AI1-AI2 and AI2-P < AI1-AI2) ===>  true. 
	if IsAttachBall(pAgent) and TutoIsPlayerScreen() and len1to2 > DIST_NOMARK_OK and len1toP<len1to2 and len2toP<len1to2 then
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
	-- 1011: shoot
	-- 203 follow the standpointsA path, if player screen and AI char2 is far enough, shoot.
	-- 107 stop moving
	if In:GetIsMyID(pAgent)==2 then
		if In:GetTutoStep()==1011  then
			--TimerShoot = TimerShoot + dTime
			if IsAttachBall(pAgent) and bHasShot == false then		-- [[and TimerShoot >= TIMERSHOOT_OK]] 
				ShootAction(pAgent)
				bHasShot = true
			end
		
		elseif In:GetTutoStep()==203 then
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
	-- 101 comes close to the AI char1 (point 1)
	-- 1011 blocks
	-- 206  follows AI char 1
	elseif In:GetIsMyID(pAgent)==4 then
		if In:GetTutoStep()==101 then
			bHasBlocked = false
			--TimerBlock = 0
			MoveToPointAction(pAgent, SVector(7.4,0,-1.55))
			
		elseif In:GetTutoStep()==1011 then
			if MoveToPointAction(pAgent, SVector(7.4,0,-1.55))== false then
				pOppPlayer = In:GetAgentByID(2)			-- player's character : id 1
				if pOppPlayer~=nil and In:GetState(pOppPlayer)== STATE_SHOOT and bHasBlocked == false then
					--TimerBlock = TimerBlock + dTime
					--if TimerBlock >= TIMERBLOCK_OK then
					Out:Debug(In:GetBlockProb(pAgent))
					if In:GetBlockProb(pAgent)>50 then
						BlockAction(pAgent)
					end
				end
			end
			
		elseif In:GetTutoStep()==102  then
			bHasBlocked = false
			TimerBlock = 0
			if IsAttachBall(pAgent)==true then		-- bug fix : if AI char 2 catch the ball, throw it
				ShootAction(pAgent)
			else
				stop(pAgent)
			end
		
		elseif In:GetTutoStep()==203 then
			pOppPlayer = In:GetAgentByID(2)			-- AI char1  ID 
			vecDiff = In:GetLocation(pOppPlayer) - In:GetLocation(pAgent)
			if vecDiff:Length() > DIST_MARK_MAX then		-- 071031 mark distance (old = 0.5)
				GenDirKey(pAgent,vecDiff)
			else
				stop(pAgent)
			end
			
		else
			stop(pAgent)
		end
	end

end

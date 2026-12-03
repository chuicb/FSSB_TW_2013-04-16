In = {}
Out = {}
Adaptor = {}

--bHasShot = false
nCountShoot = 0
COUNTSHOOT_OK = 30

-- for move
FrameCountNewDir = 0
FRAMECOUNTNEWDIR_UPDATE = 6
DIST_POINT_MAX = 0.1
fDistPos = DIST_POINT_MAX

-- for random move
X_Bottom = 3.0
X_Top = 11.0
Z_Left = -7.0
Z_Right = 7.0
DISTRIM_MIN = 2.5
DISTRIM_MAX = 10.0

TargetSpot = {
-- blue
	SVector(10.6,0.0,1.7),
	SVector(10.6,0.0,-1.7),
	SVector(9.5,0.0,0.7),	
	SVector(9.5,0.0,-0.7),
	SVector(9.0,0.0,0.0),	
-- blue end
}

MAX_TARGETSPOT_COUNT = 5

nPrevTargetSpot = 0
nCurTargetSpot = 1

nShootFrame = 0
STEP_SHOOT = 1

bPassCall = false
nPlayerMode = 0
nPrevPlayerMode = 0

nPreBallState = 0
nCurBallState = 0

bClearMovingStart = false

nWaitActionFrame = 10
nActionFrameCount = 0

-- nRandomFake = -1		-- 070706 fabien no fake no pass version
-----------------
-- ACTION
----------------


function LayupAction(pAgent)

	fDistPos = DIST_POINT_MAX
	pLoc = In:GetLocation(pAgent)
	vRimLoc = In:GetGoalLocation()
	vDirToRim = vRimLoc - pLoc
	vDirToRim = vDirToRim:Normalize()
	
	pAgent:SetOldDirKeyCode( GF_KEYCODE_NONE)

	if nShootFrame == 0 then
		Out:DebugStr("Shoot Dir Gen")
		GetShootDirKey(pAgent , vDirToRim)
		Out:DebugStr("Shoot Dir Gen End")
		Out:SendKeycode(pAgent, GF_KEYCODE_D, true)
		Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)
	end
	
	--if nCurTargetSpot == 1 then
	--	Out:SendKeycode(pAgent, GF_KEYCODE_RIGHT, true)
	--elseif nCurTargetSpot == 2 then
	--	Out:SendKeycode(pAgent, GF_KEYCODE_LEFT, true)
	--elseif nCurTargetSpot == 3 then
	--	Out:SendKeycode(pAgent, GF_KEYCODE_DIR_9, true)
	--elseif nCurTargetSpot == 4 then
	--	Out:SendKeycode(pAgent, GF_KEYCODE_DIR_7, true)
	--else
	--	Out:SendKeycode(pAgent, GF_KEYCODE_UP, true)
	--end	
	
	
	nShootFrame = nShootFrame + 1
	Out:DebugStr(string.format("nShootFrame = %d" , nShootFrame))
end
-- move to position, return true if moved, false if close to the point
function MoveToPointAction(pAgent, StayPoint)
	
	pLoc = In:GetLocation(pAgent)
	NextDir = StayPoint - pLoc
	len = NextDir:Length()

	Out:DebugStr(string.format("fDistPos = %f", fDistPos))

	if len < fDistPos then		
		
		Out:KeyClear(pAgent)
		stop(pAgent)	
		
		nActionFrameCount = nActionFrameCount + 1
		
		if nActionFrameCount > nWaitActionFrame then
			nActionFrameCount = 0
			return true
		end
		
		return false
	end

	if fDistPos > 0.5 then
		if fDistPos > 1.0 then
			fDistPos = fDistPos + 0.05
		else
			fDistPos = fDistPos + 0.01
		end 
	else
		fDistPos = fDistPos + 0.005
	end
	
	GenDirKey(pAgent, NextDir)	
	EvadeClosestAgent(pAgent, NextDir)
	
	return false
end


function GetNextTargetPos()
	nPrevTargetSpot = nCurTargetSpot
			
	repeat 
		nTempTarget = math.random( 1 , MAX_TARGETSPOT_COUNT )
	until nTempTarget ~= nCurTargetSpot
	
	nCurTargetSpot = nTempTarget
	--Out:DebugStr(string.format("Change Target = %d", nCurTargetSpot))
end
-----------------
-- DECISION
----------------



--enum FSM_PLAY 
--{
	--FSM_NO,
	--FSM_PLAY_ATTACK,     // 볼을 가진 공격수 
	--FSM_PLAY_OFFENCE,    // 볼을 가지지 않은 공격수 
	--FSM_PLAY_DEFENCE,    // 수비수 
--};



function Start(pAgent, dTime)

	if pAgent == nil then		
		return
	end	
	
	nPrevPlayerMode = nPlayerMode
	nPlayerMode = In:GetPlayerMode(pAgent)
	
	nPreBallState = nCurBallState
	nCurBallState = In:GetBallState()	
	
	if nShootFrame > 0 and (nCurBallState == BALLSTATE_SHOOT or nCurBallState == BALLSTATE_LOSE) then
		Out:KeyClear(pAgent)
		Out:SendKeycode(pAgent, GF_KEYCODE_D, false)
		Out:SendKeycode(pAgent, GF_KEYCODE_D_, false)
		Out:SetActionCompleted(pAgent)
		nShootFrame = 0
		pAgent:SetOldDirKeyCode( GF_KEYCODE_NONE)
		
		return
	end
	
	if nCurBallState == BALLSTATE_USER then		
		if IsAttachBall(pAgent)==true then
			if In:IsBallClear()==false then				
				MoveToClearPoint(pAgent)
				return
			end
			
			if IsOneGo(pAgent)==true then				
				LayupAction(pAgent)
				GetNextTargetPos()								
				return
			end
				
			if In:IsAIAutoMode()==true then		-- 자동모드
				
				if MoveToPointAction(pAgent, TargetSpot[nCurTargetSpot])==true then
					LayupAction(pAgent)
					GetNextTargetPos()				
				end
			
			else								-- 수동모드	
				if In:IsReadyToAction(pAgent)==true then
					LayupAction(pAgent)
					GetNextTargetPos()
				end
				
				if nShootFrame == 0 then
					MoveToPointAction(pAgent, TargetSpot[nCurTargetSpot])					
				end			
			end			
		else			
			Out:KeyClear(pAgent)
			stop(pAgent)	
		end				
	else
		MoveToBallActionShort(pAgent, In:GetBallLocation())	
	end
end



In = {}
Out = {}
Adaptor = {}

--bHasShot = false
nCountShoot = 0
COUNTSHOOT_OK = 30

-- for move
FrameCountNewDir = 0
FRAMECOUNTNEWDIR_UPDATE = 6
DIST_POINT_MAX = 0.5
fDistPos = DIST_POINT_MAX

-- for random move
X_Bottom = 3.0
X_Top = 11.0
Z_Left = -7.0
Z_Right = 7.0
DISTRIM_MIN = 2.5
DISTRIM_MAX = 10.0

TargetSpot = {
-- red
	SVector(11.0,0.0,6.5),
	SVector(11.0,0.0,-6.5),
	SVector(8.0,0.0,6.0),	
	SVector(8.0,0.0,-6.0),
	SVector(5.8,0.0,4.6),
	SVector(5.8,0.0,-4.6),
	SVector(4.1,0.0,2.8),
	SVector(4.1,0.0,-2.8),
	SVector(3.4,0.0,0.0),
-- red end

-- yellow
	SVector(11.0,0.0,4.5),
	SVector(11.0,0.0,-4.5),
	SVector(8.5,0.0,4.5),	
	SVector(8.0,0.0,-4.5),
	SVector(6.5,0.0,2.7),
	SVector(6.5,0.0,-2.7),
	SVector(5.8,0.0,0.0)
-- yellow end

}

MAX_TARGETSPOT_COUNT = 16

nPrevTargetSpot = 0
nCurTargetSpot = 1

nShootFrame = 0
nPassActionFrame = 0
STEP_SHOOT = 1

bPassCall = false
nPlayerMode = FSM_NO
nPrevPlayerMode = FSM_NO

nPreBallState = BALLSTATE_NONE
nCurBallState = BALLSTATE_NONE

bClearMovingStart = false

nWaitActionFrame = 10
nActionFrameCount = 0


-- nRandomFake = -1		-- 070706 fabien no fake no pass version
-----------------
-- ACTION
----------------


function ShootAction(pAgent)

	Out:KeyClear(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_D, true)
	Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)

	nShootFrame = nShootFrame+1	
	--nCountShoot = 0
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
	
	if fDistPos > 1.0 then
		if fDistPos > 1.5 then
			fDistPos = fDistPos + 0.5
		else
			fDistPos = fDistPos + 0.1
		end 
	else
		fDistPos = fDistPos + 0.01
	end

	GenDirKey(pAgent, NextDir)	
	EvadeClosestAgent(pAgent, NextDir)
	
	return false
end

function JumpShootAction(pAgent)
	fDistPos = DIST_POINT_MAX
	Out:KeyClear(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_D, true)
	Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)	
	
	nShootFrame = nShootFrame+1
	
	Out:SetActionCompleted(pAgent)
	
	Out:DebugStr("JumpShootAction!!!!")
end

function GetNextTargetPos()
	nPrevTargetSpot = nCurTargetSpot
			
	repeat 
		nTempTarget = math.random( 1 , MAX_TARGETSPOT_COUNT )
	until nTempTarget ~= nCurTargetSpot
	
	nCurTargetSpot = nTempTarget
	--Out:DebugStr(string.format("Change Target = %d", nCurTargetSpot))
end

function PassCallAction(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_S, true)
	--Out:SendKeycode(pAgent, GF_KEYCODE_S, false)	
	
	bPassCall= true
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
	
	if IsShooting()==true and nShootFrame>0 then
		Out:KeyClear(pAgent)
		Out:SendKeycode(pAgent, GF_KEYCODE_D, false)
		Out:SendKeycode(pAgent, GF_KEYCODE_D_, false)
		Out:SetActionCompleted(pAgent)
		pAgent:SetDirKeyCode(GF_KEYCODE_NONE)
		pAgent:SetOldDirKeyCode(GF_KEYCODE_NONE)
		nShootFrame = 0
		--Out:DebugStr("Shoot state clear")
		return		
	end
	

	
	if nCurBallState == BALLSTATE_USER then	
		if IsAttachBall(pAgent)==true then
			if In:IsBallClear()==false then				
				MoveToClearPoint(pAgent)
				return
			end
			
			if IsOneGo(pAgent)==true then
				
				JumpShootAction(pAgent)
				GetNextTargetPos()				
				--Out:DebugStr("IsOneGo!!!!!!!!!!!! IsOneGo!!!!!!!!!!!! SHOOOT!!!!!!!!!!")					
				return
			end
				
			if In:IsAIAutoMode()==true then		-- 자동모드
				
				if MoveToPointAction(pAgent, TargetSpot[nCurTargetSpot])==true then
					JumpShootAction(pAgent)
					GetNextTargetPos()
					--Out:DebugStr("ARRIVE!!!!!!!!!!!! ARRIVE!!!!!!!!!!!! SHOOOT!!!!!!!!!!")					
				end
			
			else								-- 수동모드						
				if In:IsReadyToAction(pAgent)==true then
					--Out:DebugStr("READY!!!!!!!!!!!! READY!!!!!!!!!!!! SHOOOT!!!!!!!!!!")
					JumpShootAction(pAgent)
					GetNextTargetPos()
				end
				
				MoveToPointAction(pAgent, TargetSpot[nCurTargetSpot])
			end			
		else		
			if nPlayerMode == FSM_PLAY_OFFENCE and nCurBallState == BALLSTATE_USER and (nPreBallState == BALLSTATE_LOSE or nPreBallState == BALLSTATE_SHOOT) then				
				
				--Out:DebugStr("Call Action")				
				if nPassActionFrame == 0 then	
					Out:KeyClear(pAgent)
					Out:SendKeycode(pAgent, GF_KEYCODE_D, false)
					Out:SendKeycode(pAgent, GF_KEYCODE_D_, false)
					Out:SetActionCompleted(pAgent)
					
					stop(pAgent)
				else
					--Out:DebugStr("Pass Call")
					stop(pAgent)
					PassCallAction(pAgent)
				end
				
				nPassActionFrame = nPassActionFrame + 1
				
				
			else
				Out:KeyClear(pAgent)
				stop(pAgent)
				--Out:DebugStr(string.format("!!!! nPlayerMode : %d , nCurBall : %d , nPrevBallState : %d" ,nPlayerMode,  nCurBallState, nPreBallState))
			end
			
		end				
	else
		MoveToBallActionShort(pAgent, In:GetBallLocation())		
	end

end


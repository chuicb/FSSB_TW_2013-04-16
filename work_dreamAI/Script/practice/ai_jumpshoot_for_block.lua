---------------
-- INCLUDE
---------------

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
	SVector(5.8,0.0,0.0),
-- yellow end

-- blue
	SVector(10.0,0.0,1.3),
	SVector(10.0,0.0,-1.3),
	SVector(9.5,0.0,0.7),	
	SVector(9.5,0.0,-0.7),
	SVector(10.0,0.0,0.0),
	
-- blue end

-- green
	SVector(10.0,0.0,2.8),
	SVector(10.0,0.0,-2.8),
	SVector(9.6,0.0,2.4),	
	SVector(9.6,0.0,-2.4),
	SVector(8.5,0.0,1.6),
	SVector(8.5,0.0,-1.6),
	SVector(7.4,0.0,0.0)
-- green end

}

MAX_TARGETSPOT_COUNT = 28

nPrevTargetSpot = 0
nCurTargetSpot = 1

nShootFrame = 0
STEP_SHOOT = 1

nWaitingActionFrame = 0

bPassCall = false
nPlayerMode = 0
nPrevPlayerMode = 0

nPreBallState = 0
nCurBallState = 0

bClearMovingStart = false

nWaitActionFrame = 10
nActionFrameCount = 0


-----------------
-- ACTION
----------------

function JumpShootAction(pAgent)
	fDistPos = DIST_POINT_MAX
	Out:KeyClear(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_D, true)
	Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)	
	
	nShootFrame = nShootFrame+1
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
function GetNextTargetPos()
	nPrevTargetSpot = nCurTargetSpot
			
	repeat 
		nTempTarget = math.random( 1 , MAX_TARGETSPOT_COUNT )
	until nTempTarget ~= nCurTargetSpot
	
	nCurTargetSpot = nTempTarget	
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
				return
			end
			
			if IsOneGo(pAgent)==true then
				--Out:DebugStr("OneGo true")
			else
				--Out:DebugStr("OneGo false")
			end
				
			if In:IsAIAutoMode()==true then		-- 자동모드
				
				if MoveToPointAction(pAgent, TargetSpot[nCurTargetSpot])==true then
					JumpShootAction(pAgent)
					GetNextTargetPos()				
				end
			
			else								-- 수동모드						
				if In:IsReadyToAction(pAgent)==true then
					JumpShootAction(pAgent)
					GetNextTargetPos()
				end
				
				MoveToPointAction(pAgent, TargetSpot[nCurTargetSpot])
			end			
		else			
			Out:KeyClear(pAgent)
			stop(pAgent)	
		end				
	else	
		MoveToBallActionShort(pAgent, In:GetBallLocation())		
	end
end

















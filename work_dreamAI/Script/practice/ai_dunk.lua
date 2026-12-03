
In = {}
Out = {}
Adaptor = {}

--bHasShot = false
nCountShoot = 0
COUNTSHOOT_OK = 30

-- for move
FrameCountNewDir = 0
FRAMECOUNTNEWDIR_UPDATE = 6
DIST_POINT_MAX = 0.3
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

MAX_TARGETSPOT_COUNT = 12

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


function DunkAction(pAgent)
	fDistPos = DIST_POINT_MAX
	Out:SendKeycode(pAgent, GF_KEYCODE_F, true)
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

	if fDistPos > 0.5 then
		if fDistPos > 1.0 then
			fDistPos = fDistPos + 0.3
		else
			fDistPos = fDistPos + 0.02
		end 
	else
		fDistPos = fDistPos + 0.01
	end
	
	GenDirKey(pAgent, NextDir)	
	EvadeMove(pAgent, NextDir)
	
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
		
	if nShootFrame > 0 and nCurBallState == BALLSTATE_LOSE or nCurBallState == BALLSTATE_SHOOT then
		Out:KeyClear(pAgent)
		Out:SendKeycode(pAgent, GF_KEYCODE_F, false)
		Out:SetActionCompleted(pAgent)
		nShootFrame = 0
	end	
	
	if nCurBallState == BALLSTATE_USER then	
		if IsAttachBall(pAgent)==true then
			if In:IsBallClear()==false then				
				MoveToClearPoint(pAgent)
				return
			end
			
			if IsOneGo(pAgent)==true then				
				DunkAction(pAgent)
				GetNextTargetPos()								
				return
			end
				
			if In:IsAIAutoMode()==true then		-- 자동모드
				
				if MoveToPointAction(pAgent, TargetSpot[nCurTargetSpot])==true then
					DunkAction(pAgent)
					GetNextTargetPos()				
				end
			
			else								-- 수동모드	
				if In:IsBallClear()==false then				
					MoveToClearPoint(pAgent)					
				else
					 
					if In:IsReadyToAction(pAgent)==true then
						DunkAction(pAgent)
						GetNextTargetPos()
					end
					
					MoveToPointAction(pAgent, TargetSpot[nCurTargetSpot])					
				end
			end
			
			
		else			
			Out:KeyClear(pAgent)
			stop(pAgent)	
		end				
	else -- if nCurBallState == BALLSTATE_LOSE or nCurBallState == BALLSTATE_SHOOT then
		MoveToBallActionShort(pAgent, In:GetBallLocation())
	end
end

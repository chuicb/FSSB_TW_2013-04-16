In = {}
Out = {}
Adaptor = {}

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

TargetSpot = {
-- red
	SVector(11.0,0.0,6.5),	
	SVector(8.0,0.0,6.0),	
	SVector(5.8,0.0,4.6),	
	SVector(4.1,0.0,2.8),	
	SVector(3.4,0.0,0.0),
	SVector(4.1,0.0,-2.8),
	SVector(5.8,0.0,-4.6),
	SVector(8.0,0.0,-6.0),
	SVector(11.0,0.0,-6.5)
-- red end
}

MAX_TARGETSPOT_COUNT = 9

nPrevTargetSpot = 0
nCurTargetSpot = 1

nShootFrame = 0
STEP_SHOOT = 1

bPassCall = false
nPlayerMode = 0
nPrevPlayerMode = 0

nPreBallState = 0
nCurBallState = 0

nDirectPassKeyCode = 0

-- nRandomFake = -1		-- 070706 fabien no fake no pass version
-----------------
-- ACTION
----------------

function PassAction(pAgent)	

	nDirectPassKeyCode = In:GetDirectPassToChiefForKeyCode(pAgent)
	pChiefAgent = In:GetChiefAgent( pAgent )
	
	if pChiefAgent == nil then		
		Out:SendKeycode(pAgent, GF_KEYCODE_S, true)		
		return
	end
	
	vChiefLoc = In:GetLocation(pChiefAgent)
	vAILoc = In:GetLocation(pAgent)
	
	vDirToChief = vChiefLoc - vAILoc
	
	GenDirKey(pAgent, vDirToChief)
	
	Out:SendKeycode(pAgent, nDirectPassKeyCode , true)
	
	Out:SetActionCompleted(pAgent)
	
	nPassFrame = nPassFrame + 1
end

-- move to position, return true if moved, false if close to the point
function MoveToPointAction(pAgent, StayPoint)
		
	pLoc = In:GetLocation(pAgent)
	NextDir = StayPoint - pLoc
	len = NextDir:Length()

	if len < DIST_POINT_MAX then				
		Out:KeyClear(pAgent)
		stop(pAgent)
		return true
	end
	
	GenDirKey(pAgent, NextDir)	
	EvadeClosestAgent(pAgent, NextDir)
	
	return false
end




function GetNextTargetPos()
	nPrevTargetSpot = nCurTargetSpot
	
	nCurTargetSpot = nCurTargetSpot + 1
	
	if nCurTargetSpot > MAX_TARGETSPOT_COUNT then
		nCurTargetSpot = 1
	end	
				
	--repeat 
	--	nTempTarget = math.random( 1 , MAX_TARGETSPOT_COUNT )
	--until nTempTarget ~= nCurTargetSpot
	
	--nCurTargetSpot = nTempTarget	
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
	
	if nCurBallState == BALLSTATE_PASS and nPassFrame > 0 then
		Out:SendKeycode(pAgent, GF_KEYCODE_Q , false)
		Out:SendKeycode(pAgent, GF_KEYCODE_S , false)
		Out:SendKeycode(pAgent, nDirectPassKeyCode , false)
		nPassFrame = 0	
		Out:SetActionCompleted(pAgent)
		GetNextTargetPos()
		--pAgent:SetDirKeyCode(GF_KEYCODE_NONE)
		--pAgent:SetOldDirKeyCode(GF_KEYCODE_NONE)
	end
	
	if IsAttachBall(pAgent)==true and In:IsReadyToAction(pAgent) then
		PassAction(pAgent)
	else
	
		if MoveToPointAction(pAgent, TargetSpot[nCurTargetSpot])==true then
			GetNextTargetPos()
		end
		
	end
end

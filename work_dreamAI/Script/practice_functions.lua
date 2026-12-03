function HasMoved(pAgent)
	pLoc = In:GetLocation(pAgent)
	dX = pLoc:GetX() - vLastLoc.x
	dZ = pLoc:GetZ() - vLastLoc.z
	len = math.sqrt(math.pow(dX, 2) + math.pow(dZ, 2))

	
	-- 이전 location의 갱신.. 다른 함수에 포함 하면 HasMoved 함수 기능은 "최근 저장한 pLastLoc에 비해서 이동했나 ?" 같다.
	-- 여기에만 있으면 함수 기능은 "최근 HasMoved의 call 부터 이동했나 ?" 같은 것이다.
	vLastLoc.x = pLoc:GetX()
	vLastLoc.z = pLoc:GetZ()

	if len < DIST_EffectiveMove then
		Out:Debug(count_HasNotMoved)		-- test
		count_HasNotMoved = count_HasNotMoved + 1		-- 070517 fabien
		-- 070517 fabien test
		if count_HasNotMoved < COUNT_HasNotMovedToPass then		-- if has not moved, check that the not move count is more than 10. if so, move is an obvious fail. if not, increment the counter but dont inform the script that move has failed, by returning a 0
			return true
		end
		count_HasNotMoved	= 0	
		-- 070517 fabien test end
		return false
	end
	
	count_HasNotMoved = 0		-- 070517 fabien
	return true
end
-- 070515 fabien end


FrameCount = {}
OldFrameCount = {} 		-- bhcho 070511수정 : 방향 수정 빈번히 일어나지 않게

-- 맨 처음에 한 번 불리는 함수
function fntInitCall(pAdaptor)
	Adaptor = pAdaptor
	In = Adaptor:GetInput()
	Out = Adaptor:GetOutput()	

	-- 070510 fabien TEST
	AgentProfile_Add("Average")
	
	FrameCount = 0
	OldFrameCount = 0			-- bhcho 070510
	
	math.randomseed(os.time())
end

-- 매 프레임마다 불리는 함수
function fntPerFrame(pFF0, pFF1)	
	 FrameCount = FrameCount+1
	 if FrameCount==10000 then
		FrameCount=0
	end	
end 


function fntCommon(pAgent,  pFF)
	Team = In:GetTeam(pAgent)
	nth = pAgent:Getnth()
	
	--Out:DebugStr("fntCommon : nTH") -- "+ Team + "	" + nth + "STATE : " + pAgent:GetState() + " PressedW : " + pAgent:GetbIsWPressed())
	--Out:Debug(pAgent:Getnth())
	if In:IsAICharacter(pAgent)==true then
		if pAgent:GetState() ~= STATE_StandD and pAgent:GetState() ~= STATE_MoveA and pAgent:GetbIsWPressed()==true then -- bhcho 070510 : 박스아웃 해제위한 조건 변경
			Out:SendKeycode(pAgent, GF_KEYCODE_W, false)
			pAgent:SetbIsWPressed(false)
		end
		if pAgent:GetState() ~= STATE_StandD and pAgent:GetbIsAPressed()==true then -- bhcho 070514 : 슛견제 해제위한 조건 변경
			Out:SendKeycode(pAgent, GF_KEYCODE_A, false)
			pAgent:SetbIsAPressed(false)
		end
	end

	pFF:SetLocation(pAgent:Getnth(),In:GetLocation(pAgent), In:GetBallLocation())
	Loc = In:GetLocation(pAgent)
	
	--Out:DebugStr("fntCommon : LocationZ") -- "+ Team + "	" + nth + "STATE : " + pAgent:GetState() + " PressedW : " + pAgent:GetbIsWPressed())
	--Out:Debug(Loc:GetZ())
	
	if Loc:GetZ() < -6.5 then
		pAgent:SetzDir(1.)
	end
	if Loc:GetZ() > 6.5 then
		pAgent:SetzDir(-1.)
	end	
end

function AICondition(pAgent) -- bhcho 070510 : AI 실행 주기 변경 start
	Team = In:GetTeam(pAgent)
	Offset = Team * 2
	if In:IsAICharacter(pAgent)==true and math.mod(FrameCount,4)==Offset then		-- bhcho 070510 end
		return true
	end
	return false
end

function MoveByFF(pAgent)
	NextDir = In:GetNextDirection(pAgent)
	GenDirKey(pAgent, NextDir)
end

function GetShootDirKey(pAgent, NextDir)
	angle = math.atan2(NextDir:GetZ(), NextDir:GetX())*ANGLE_Total/PI

	--Out:Debug(angle)
	
	local nKeyCode = 0
	
	if angle>=22.5*1. and angle<22.5*3. then	
		nKeyCode = GF_KEYCODE_DIR_7
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_7) -- 북서
	elseif angle>=22.5*3. and angle<22.5*5. then
		nKeyCode = GF_KEYCODE_LEFT
		pAgent:SetDirKeyCode(GF_KEYCODE_LEFT)
	elseif angle>=22.5*5. and angle<22.5*7. then
		nKeyCode = GF_KEYCODE_DIR_1
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_1)
	elseif angle>=22.5*7.  or angle <= (-22.5*7.) then
		nKeyCode = GF_KEYCODE_DOWN
		pAgent:SetDirKeyCode(GF_KEYCODE_DOWN)
	elseif angle >= (-22.5*7.) and angle < (-22.5*5.) then
		nKeyCode = GF_KEYCODE_DIR_3
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_3)		
	elseif angle >= (-22.5*5.) and angle < (-22.5*3.) then
		nKeyCode = GF_KEYCODE_RIGHT
		pAgent:SetDirKeyCode(GF_KEYCODE_RIGHT)
	elseif angle >= (-22.5*3.) and angle < (-22.5*1.) then
		nKeyCode = GF_KEYCODE_DIR_9
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_9)
	else
		nKeyCode = GF_KEYCODE_UP
		pAgent:SetDirKeyCode(GF_KEYCODE_UP)
	end
	
	--if pAgent:GetDirKeyCode() ~= pAgent:GetOldDirKeyCode() then -- bhcho 070514 잦은 방향  전환 방지
		--Out:DebugStr("if pAgent:GetDirKeyCode() ~= pAgent:GetOldDirKeyCode() then")
		--if pAgent:GetState() ~= STATE_MoveO or (pAgent:GetState() == STATE_MoveO and FrameCount >= OldFrameCount+4) then
			Out:DebugStr(string.format("nKeyCode : %d",pAgent:GetDirKeyCode()))
			--Out:DebugStr(string.format("SendKeycode : %d -> %d",pAgent:GetOldDirKeyCode(),pAgent:GetDirKeyCode()))
			Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false)
			Out:SendKeycode(pAgent, pAgent:GetDirKeyCode(), true)
			pAgent:SetOldDirKeyCode(pAgent:GetDirKeyCode())
			OldFrameCount = FrameCount		-- bhcho 070510 
			--Out:DebugStr("SendKeycode end")			
		--end
	--end
end

function GenDirKey(pAgent, NextDir)
	
	--Out:DebugStr("GenDirKey")
	
	angle = math.atan2(NextDir:GetZ(), NextDir:GetX())*ANGLE_Total/PI

	--Out:Debug(angle)
	
	local nKeyCode = 0
	
	if angle>=22.5*1. and angle<22.5*3. then	
		nKeyCode = GF_KEYCODE_DIR_7
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_7) -- 북서
	elseif angle>=22.5*3. and angle<22.5*5. then
		nKeyCode = GF_KEYCODE_LEFT
		pAgent:SetDirKeyCode(GF_KEYCODE_LEFT)
	elseif angle>=22.5*5. and angle<22.5*7. then
		nKeyCode = GF_KEYCODE_DIR_1
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_1)
	elseif angle>=22.5*7.  or angle <= (-22.5*7.) then
		nKeyCode = GF_KEYCODE_DOWN
		pAgent:SetDirKeyCode(GF_KEYCODE_DOWN)
	elseif angle >= (-22.5*7.) and angle < (-22.5*5.) then
		nKeyCode = GF_KEYCODE_DIR_3
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_3)		
	elseif angle >= (-22.5*5.) and angle < (-22.5*3.) then
		nKeyCode = GF_KEYCODE_RIGHT
		pAgent:SetDirKeyCode(GF_KEYCODE_RIGHT)
	elseif angle >= (-22.5*3.) and angle < (-22.5*1.) then
		nKeyCode = GF_KEYCODE_DIR_9
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_9)
	else
		nKeyCode = GF_KEYCODE_UP
		pAgent:SetDirKeyCode(GF_KEYCODE_UP)
	end
	
	--Out:DebugStr(string.format("DirKeyCode - %d",pAgent:GetDirKeyCode()))
	--Out:DebugStr(string.format("OldDirKeyCode - %d",pAgent:GetOldDirKeyCode()))
	--Out:DebugStr(string.format("keycode - %d",nKeyCode))
	
	
	--if pAgent:GetDirKeyCode() ~= pAgent:GetOldDirKeyCode() then -- bhcho 070514 잦은 방향  전환 방지
		--Out:DebugStr("잦은 방향  전환 방지")
		if pAgent:GetState() ~= STATE_MoveO or (pAgent:GetState() == STATE_MoveO and FrameCount >= OldFrameCount+4) then
			--Out:DebugStr("SendKeycode")
			--Out:DebugStr(string.format("SendKeycode : %d -> %d",pAgent:GetOldDirKeyCode(),pAgent:GetDirKeyCode()))
			Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false)
			Out:SendKeycode(pAgent, pAgent:GetDirKeyCode(), true)
			pAgent:SetOldDirKeyCode(pAgent:GetDirKeyCode())
			OldFrameCount = FrameCount		-- bhcho 070510 
			--Out:DebugStr("SendKeycode end")			
		end
	--end
end

function EvadeMove(pAgent, Dir)
	Team = In:GetTeam(pAgent)
	
	--Out:DebugAgentState(pAgent)
	
	if Team==0 then
		pOppPlayer = In:GetClosestAgentTeam(1, In:GetLocation(pAgent)) -- exception, location 정보 이상, 확인 필요
	else
		pOppPlayer = In:GetClosestAgentTeam(0, In:GetLocation(pAgent))
	end
	
	if pOppPlayer == nil then
		--Out:DebugStr("GetClosestAgentTeam Error")
		return
	end	
	
	pLoc = In:GetLocation(pAgent)
	pOppLoc = In:GetLocation(pOppPlayer)
	
	if In:CheckAgentLocationByLocation(Dir, In:GetLocation(pAgent), pOppPlayer)==true then
		diffVect = pLoc-pOppLoc
		len = diffVect:Length()
		Angle = 0

		if len < DIST_Evade then
			Angle = ANGLE_Evade * PI / ANGLE_Total * pAgent:GetzDir()
		end

		Dir = Dir:RotateAboutGlobalY(Angle)

	end
	GenDirKey(pAgent, Dir)
	
end

function EvadeClosestAgent(pAgent, Dir)
	
	--Team = In:GetTeam(pAgent)
	pLoc = In:GetLocation(pAgent)	
	pClosestAgent = In:GetClosestAgentFromAgent(pAgent)
	
	if pClosestAgent == nil then
		return
	end	
	
	pOppLoc = In:GetLocation(pClosestAgent)
	
	if In:CheckAgentLocationByLocation(Dir, In:GetLocation(pAgent), pClosestAgent)==true then
		diffVect = pLoc-pOppLoc
		len = diffVect:Length()
		Angle = 0

		if len < DIST_Evade then
			Angle = ANGLE_Evade * PI / ANGLE_Total * pAgent:GetzDir()
		end

		Dir = Dir:RotateAboutGlobalY(Angle)

	end
	GenDirKey(pAgent, Dir)	
end

function EvadeClosestAgentShort(pAgent, Dir)
	
	--Team = In:GetTeam(pAgent)
	pLoc = In:GetLocation(pAgent)	
	pClosestAgent = In:GetClosestAgentFromAgent(pAgent)
	
	if pClosestAgent == nil then
		return
	end	
	
	pOppLoc = In:GetLocation(pClosestAgent)
	
	if In:CheckAgentLocationByLocation(Dir, In:GetLocation(pAgent), pClosestAgent)==true then
		diffVect = pLoc-pOppLoc
		len = diffVect:Length()
		Angle = 0

		if len < DIST_Evade1 then
			Angle = ANGLE_Evade * PI / ANGLE_Total * pAgent:GetzDir()
		end

		Dir = Dir:RotateAboutGlobalY(Angle)

	end
	GenDirKey(pAgent, Dir)	
end

function stop(pAgent)
	if pAgent:GetOldDirKeyCode() ~= GF_KEYCODE_NONE then
		Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false)
		pAgent:SetOldDirKeyCode( GF_KEYCODE_NONE)
	end
end

function GetDefencePoint(pAgent)
	MarkAgent = In:GetAgentToMark(pAgent) -- 2:2 이상
	if MarkAgent==nil then
		return
	end
	bLoc = In:GetLocation(MarkAgent)

	Point = bLoc -- 그냥 추적...	

	if bLoc:GetZ() < Z_MiddleBorder and bLoc:GetZ() > - Z_MiddleBorder then
		Point = bLoc + SVector(DIST_Mark,0,0)
	elseif bLoc:GetZ() >= Z_MiddleBorder then
		Point = bLoc + SVector(DIST_Mark , 0 , - DIST_Mark)
	else
		Point = bLoc + SVector(DIST_Mark,0,DIST_Mark)
	end
	return Point
end

-- FSM 조건
function IsAttachBall(pAgent)
	ret = In:IsAttachBall(pAgent)
	return ret
end

function HaveToMove(pAgent)
	NextDir = In:GetNextDirection(pAgent)
	if NextDir:Length()>=DIST_MinMove then
		return true
	end
	return false
end

_=[[function CanShoot(pAgent, prob)
	if In:GetShootProb(pAgent)>prob then
		return true
	end
	return false
end ]] -- 070516 fabien

function CanBlock(pAgent, prob)
	if In:GetBlockProb(pAgent)>prob then
		return true
	end
	return false
end

function CanSteal(pAgent, prob)
	if In:GetStealProb(pAgent)>prob then
		return true
	end
	return false
end

function HaveToMoveMTMDefence(pAgent)
	aLoc = In:GetLocation(pAgent)
	
	Point = GetDefencePoint(pAgent)
	diffVect = aLoc-Point
--	if diffVect:Length()>2.0 or diffVect:Length()<0.5 then
	if diffVect:Length()>DIST_MoveMark then
		return true
	end
	return false
	
end

function IsDefence(pAgent)
	if In:IsDefence(pAgent)==true then
		return true
	end
	return false
end

function IsOffence(pAgent)
	if In:IsAttachBall(pAgent)==false and In:IsDefence(pAgent)==false then
		return true
	end
	return false
end

function IsLoseBall()
	-- 070516 fabien
	if In:GetBallState()==BALLSTATE_LOSE then
		return true
	end
	return false
	--  070516 fabien endend
end

function IsNoGoal()
	return In:IsNoGoal()
end

function IsBallDistanceGT(pAgent, distance)
	aLoc = In:GetLocation(pAgent)
	bLoc = In:GetBallLocation()
	diffVect = aLoc-bLoc
	if diffVect:Length() > distance then
		return true
	end
	return false
end

function IsBallDistanceLT(pAgent, distance)
	aLoc = In:GetLocation(pAgent)
	bLoc = In:GetBallLocation()
	diffVect = aLoc-bLoc
	if diffVect:Length() < distance then
		return true
	end
	return false
end

function IsStealFailed(pAgent)
	return In:IsStealFailed(pAgent)
end

function CanRebound(pAgent)
	if IsBallDistanceLT(pAgent, Dist_Rebound())==true then
		bLoc = In:GetBallLocation()
		aLoc = In:GetLocation(pAgent)
		diffVect = aLoc-bLoc
		
		bY = bLoc:GetY()
		if bY >= y_ReboundBall()  then
			return true   
		end
	end

	return false
	
end

function IsShooting() -- 구현 변경 필요
	--  070516 fabien
	_=[[BallLoc = In:GetBallLocation()
	bY = BallLoc:GetY()
	if bY >= Y_ShootBall then
		return true
	end
	return false]]
	if In:GetBallState() == BALLSTATE_SHOOT then
		return true
	end
	return false
	--  070516 fabien end
end

function IsOppDistanceLT(pAgent, distance)
	Team = In:GetTeam(pAgent)
	if Team==0 then
		pOppPlayer = In:GetClosestAgentTeam(1, In:GetLocation(pAgent))
	else
		pOppPlayer = In:GetClosestAgentTeam(0, In:GetLocation(pAgent))
	end
	aLoc = In:GetLocation(pAgent)
	oLoc = In:GetLocation(pOppPlayer)
	diff = aLoc-oLoc
	if diff:Length() < distance then
		return true	
	end
	return false
end

function IsOneGo(pAgent)
	return In:IsOneGo(pAgent)
end

function IsPassRequest(pAgent)
	Request = In:GetPassRequestAgent(pAgent)
	if Request==nil then
		return false
	end
	return true
end

function IsAgent3PointRegion(pAgent)
	Player = In:GetAgent3PointRegion(pAgent)
	if Player==nil then
		return false
	end
	return true
end

function IsClosestAgentLoseBallNoGoal(pAgent)
	Team = In:GetTeam(pAgent)
	BallLoc = In:GetBallLocation()
	ClosestAgent = In:GetClosestAgentTeam(Team, BallLoc)
	if pAgent:Getnth()==ClosestAgent:Getnth() then
		return true
	end
	return false
end

function IsBoundary(Loc)
	x = Loc:GetX()
	z = Loc:GetZ()
	
	if x < X_ForeBound or x > X_BackBound then
		return true
	end
	
	if z < Z_LeftBound or z > Z_RightBound then
		return true
	end
	return false
end

function MoveToClearPoint(pAgent)
	pLoc = In:GetLocation(pAgent)
		
	fMinDistance = 100.0
	iMinIndex = 0
	
	for index,vClearLoc in ipairs(ClearSpot) do
		vDistance = pLoc - vClearLoc
		fDistance = vDistance:Length()
		
		if fDistance < fMinDistance then
			iMinIndex = index
			fMinDistance = fDistance
		end
	end
	
	
	local vTargetLoc
	
	if iMinIndex > 0 then
		vTargetLoc = ClearSpot[iMinIndex]		
	else
		vTargetLoc = In:GetGoalLocation()		
	end
	
	pDirToClearSpot = vTargetLoc - pLoc
	pDirToClearSpot = pDirToClearSpot:Normalize()
		
	GenDirKey(pAgent, pDirToClearSpot)
	EvadeClosestAgent(pAgent, pDirToClearSpot)
end

function MoveToBallAction(pAgent, BallLoc)
	pLoc = In:GetLocation(pAgent)
	NextDir = BallLoc - pLoc
	NextDir = NextDir:Normalize()	
	
	--Out:DebugStr(string.format("ball - %f %f" , BallLoc:GetX() , BallLoc:GetZ()))
	--Out:DebugStr(string.format("ai - %f %f" , pLoc:GetX() , pLoc:GetZ()))
	--Out:DebugStr(string.format("ai dir - %f %f" , NextDir:GetX() , NextDir:GetZ()))
	
	GenDirKey(pAgent, NextDir)	
	EvadeClosestAgent(pAgent, NextDir)
	
	return false
end


function MoveToBallActionShort(pAgent, BallLoc)
	pLoc = In:GetLocation(pAgent)
	NextDir = BallLoc - pLoc
	NextDir = NextDir:Normalize()	
	
	--Out:DebugStr(string.format("ball - %f %f" , BallLoc:GetX() , BallLoc:GetZ()))
	--Out:DebugStr(string.format("ai - %f %f" , pLoc:GetX() , pLoc:GetZ()))
	--Out:DebugStr(string.format("ai dir - %f %f" , NextDir:GetX() , NextDir:GetZ()))
	
	GenDirKey(pAgent, NextDir)	
	EvadeClosestAgentShort(pAgent, NextDir)
	
	return false
end











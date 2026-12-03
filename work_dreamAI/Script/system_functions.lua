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
--		Out:Debug(count_HasNotMoved)		-- test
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
OldTurnFrameCount = {}

IsNoGoal = {}
NoGoalFrame = {}

mode = 0
MarkTableIndex = {0,0}
home_agent_list = {}
away_agent_list = {}
TurnFrame = 0
BallClearMoveFrame = {}
BallClearMoveLoc = SVector(0,0,0)
-- 맨 처음에 한 번 불리는 함수
function fntInitCall(pAdaptor)
	Adaptor = pAdaptor
	In = Adaptor:GetInput()
	Out = Adaptor:GetOutput()
	-- 070510 fabien TEST
	
	AgentProfile_Add("Average")
	
	FrameCount = 0
	OldFrameCount = 0			-- bhcho 070510
	OldTurnFrameCount = 0
	
	IsNoGoal = 0
	NoGoalFrame = 0
	
	-- bhcho 070620 start
	Pos_AgentProfile_Add(CENTER, "Easy")
	Pos_AgentProfile_Add(FORWARD, "Easy")
	Pos_AgentProfile_Add(GUARD, "Easy")
	-- bhcho 070620 end

	AllocMark()
	
	-- bhcho 070622 -- 위치가 맞는지 더 생각해 보자
	mode = GetMode()
	if mode==3 then
		GenEffectivePosition()
	end
	
	bTeam = 0
	while bTeam<=1 do
		i = 1
		while i <= mode do
			BallClearMoveFrame[bTeam*mode + i] = 0
			i = i + 1
		end
		bTeam = bTeam + 1
	end
end

-- 매 프레임마다 불리는 함수
OldBallLoc = SVector(0,0,0)
BallLoc = {}
function fntPerFrame(pFF0, pFF1)
	 FrameCount = FrameCount+1
	 if FrameCount==1000000 then
		FrameCount=0
	end
	BallLoc = In:GetBallLocation()
	if In:IsNoGoal() and IsNoGoal==0 then -- bhcho 070615
		IsNoGoal = 1
	end
	if IsNoGoal==1 then
		if In:IsNoGoal()==false then
			IsNoGoal = 2 -- 팅귐??
			NoGoalFrame = FrameCount
		end
	end
	if IsNoGoal==2 then
		if OldBallLoc:GetY()>BallLoc:GetY() then
			OldBallLoc = SVector(0,0,0)
			IsNoGoal = 3 -- 내려오기 시작
		end
		OldBallLoc = BallLoc
	end
	
--	if IsNoGoal==3 and (NoGoalFrame+30<=FrameCount or In:GetAttachBallPlayer()~=nil) then
	if IsNoGoal==3 and (BallLoc:GetY()<2. or In:GetAttachBallPlayer()~=nil) then
		IsNoGoal = 0
		OldBallLoc = SVector(0,0,0)
	end
	
	if In:GetClientState()==4 then
		TurnFrame = FrameCount
		TIME_WarmUp = math.random(90,150)
	end
	if In:GetClientState()==4 then
		if bAllocMark == false then -- 한번 만 계산하게 변경 필요
			AllocMark()
			bAllocMark = true
		end
	else
		bAllocMark = false
	end

end 


function fntCommon(pAgent,  pFF)
	Team = In:GetTeam(pAgent)
	nth = pAgent:Getnth()
--[[	s = string.format("%d %d",Team, nth)
	Out:DebugStr(s)
	if In:IsAICharacter(pAgent)==false then
		Out:Debug(9999)
	end
	]]--
--[[

	if In:IsAICharacter(pAgent)==true then
		if pAgent:GetState() ~= STATE_StandD and pAgent:GetState() ~= STATE_MoveA and pAgent:GetbIsWPressed()==true then -- bhcho 070510 : 박스아웃 해제위한 조건 변경
			Out:SendKeycode(pAgent, GF_KEYCODE_W, false)
			pAgent:SetbIsWPressed(false)
		end
		if pAgent:GetState() ~= STATE_StandD and pAgent:GetbIsAPressed()==true then -- bhcho 070604 : 슛견제 해제위한 조건 변경
			Out:SendKeycode(pAgent, GF_KEYCODE_A, false)
			pAgent:SetbIsAPressed(false)
		end
	end
	pFF:SetLocation(pAgent:Getnth(),In:GetLocation(pAgent), In:GetBallLocation())
	Loc = In:GetLocation(pAgent)
	if Loc:GetZ() < -5. then
		pAgent:SetzDir(1.)
	end
	if Loc:GetZ() > 5. then
		pAgent:SetzDir(-1.)
	end
]]--
    -- bhcho 070621 MoveO 이동 방식 변경 회피 해결 후 테스트
	dLoc = pAgent:GetNextDirection()
	if dLoc:GetX()==0 and dLoc:GetZ()==0 then
		dLoc = In:GetLocation(pAgent)
	end
	
	diffVect = 	In:GetLocation(pAgent)-dLoc
	if (diffVect:Length()<0.5 or math.mod(FrameCount,pAgent:GetPeriod())==0) or IsBoundary(In:GetLocation(pAgent)) then
--	if (diffVect:Length()<0.5) or IsBoundary(In:GetLocation(pAgent)) then
		n = 1
		local nLoc = {}
		while n<10 do
			nLoc = GetNextLocation(PositionGroup(In:GetEffPosition(pAgent)))
			if CheckDistanceCondition(pAgent, nLoc)==true then
				break
			end
			n = n + 1
		end
		pAgent:SetNextLocation(nLoc)
--		pAgent:SetPeriod(math.random(10,20))
		pAgent:SetPeriod(40)
	end
--[[
	state = In:GetState(pAgent)
--	if In:GetAttachBallPlayer() ~= nil and state==STATE_REBOUND then
	if state==STATE_REBOUND and In:GetPlayerMode(pAgent)==2 then
		if PositionGroup(In:GetEffPosition(pAgent))==CENTER and In:CheckSkill(pAgent,SKILL_TIPIN)==true then
				Out:SendKeycode(pAgent, GF_KEYCODE_D, true)
				Out:SendKeycode(pAgent, GF_KEYCODE_D, false)
				Out:DebugStr("TipIn")
		end
		return
	end
]]--
	if In:GetClientState()==5 then
		Out:KeyClear(pAgent)
		pAgent:SetPrevAction(0, FrameCount)
		Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false)
		pAgent:SetOldDirKeyCode( GF_KEYCODE_NONE)
	end
	
	MarkAgent = GetAgentToMark(pAgent)
	if pAgent:GetPrevAction()==MOVEMARK and In:IsAttachBall(MarkAgent)==false and pAgent:GetbIsWPressed()==true then
		Out:SendKeycode(pAgent, GF_KEYCODE_W, false)	
		pAgent:SetbIsWPressed(false)
	end
end

function AICondition(pAgent) -- bhcho 070510 : AI 실행 주기 변경 start
	Team = In:GetTeam(pAgent)
--	Offset = Team * 2
	Offset = Team
--	if In:IsAICharacter(pAgent)==true and math.mod(FrameCount,4)==Offset then		-- bhcho 070510 end
--	if In:IsAICharacter(pAgent)==true and math.mod(FrameCount,2)==Offset then		-- bhcho 070629
	if In:IsAICharacter(pAgent)==true and math.mod(FrameCount,AIPeriod(PositionGroup(In:GetEffPosition(pAgent))))==Offset then
		return true
	end
	return false
end

function MoveByFF(pAgent)
	NextDir = In:GetNextDirection(pAgent)
	GenDirKey(pAgent, NextDir)
end

function GenDirKey(pAgent, NextDir)

-- bhcho 070613 회피 시작
--	if pAgent:GetPrevAction()~=MOVEMARK then -- bhcho 070709
	if true then
		iPlayer = FindInterruptPlayer(pAgent, NextDir)
		if iPlayer~=nil then
			aLoc = In:GetLocation(pAgent)
			bLoc = In:GetLocation(iPlayer)
			diffVect = bLoc-aLoc
			if diffVect:Length() <DIST_Evade then -- 좀더 상세한 정의 필요?
--				if math.atan2(NextDir:GetZ(), NextDir:GetX()) > math.atan2(diffVect:GetZ(), diffVect:GetX()) then -- bhcho 070628
-- bhcho 070628 시작
				a = math.atan2(NextDir:GetZ(), NextDir:GetX())
				b = math.atan2(diffVect:GetZ(), diffVect:GetX())
				if a<0 then
					a = 2*PI + a
				end
				if b<0 then
					b = 2*PI + b
				end
				Angle = 30.
				if diffVect:Length()<0.8 then
					Angle = 90
				elseif diffVect:Length()<1.2 then
					Angle = 45
				end
				if a > b then
-- bhcho 070628 끝
					NextDir = NextDir:RotateAboutGlobalY(-Angle*PI/180.) -- +/- bhcho 0629
--					NextDir = NextDir:RotateAboutGlobalY(ANGLE_Evade) -- +/- bhcho 0629
				else
					NextDir = NextDir:RotateAboutGlobalY(Angle*PI/180.) -- +/- bhcho 0629
--					NextDir = NextDir:RotateAboutGlobalY(-ANGLE_Evade) -- +/- bhcho 0629
				end
				
--[[				
				if aLoc:GetX()>11.5 then
					NextDir = NextDir:RotateAboutGlobalY(PI)
				end
				if aLoc:GetZ()< -6 then
					NextDir = NextDir:RotateAboutGlobalY(PI/2.)
				end
				if aLoc:GetZ()> 6 then
					NextDir = NextDir:RotateAboutGlobalY(-PI/2.)
				end
]]--
			end
		end
	end
-- bhcho 070613 회피 끝
	angle = math.atan2(NextDir:GetZ(), NextDir:GetX())*ANGLE_Total/PI
	if angle>=22.5*1. and angle<22.5*3. then
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_7) -- 북서
	elseif angle>=22.5*3. and angle<22.5*5. then
		pAgent:SetDirKeyCode(GF_KEYCODE_LEFT)
	elseif angle>=22.5*5. and angle<22.5*7. then
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_1)
	elseif angle>=22.5*7.  or angle <= (-22.5*7.) then
		pAgent:SetDirKeyCode(GF_KEYCODE_DOWN)
	elseif angle >= (-22.5*7.) and angle < (-22.5*5.) then
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_3)
	elseif angle >= (-22.5*5.) and angle < (-22.5*3.) then
		pAgent:SetDirKeyCode(GF_KEYCODE_RIGHT)
	elseif angle >= (-22.5*3.) and angle < (-22.5*1.) then
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_9)
	else
		pAgent:SetDirKeyCode(GF_KEYCODE_UP)
	end

	mode = GetMode()
	bTeam = In:GetTeam(pAgent)
	nth = pAgent:Getnth()

	if pAgent:GetDirKeyCode() ~= pAgent:GetOldDirKeyCode() then -- bhcho 070514 잦은 방향 전환 방지
		state = In:GetState(pAgent)
--		if (state~=2) or (state==2 and FrameCount >= OldFrameCount+2) then
--		if (FrameCount >= OldFrameCount+1) and CountDirKey[bTeam*mode + nth]==0 then
		if (FrameCount >= OldFrameCount+1)  then
			Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false)
			Out:SendKeycode(pAgent, pAgent:GetDirKeyCode(), true)
			pAgent:SetOldDirKeyCode(pAgent:GetDirKeyCode())
			OldFrameCount = FrameCount		-- bhcho 070510 
			
			CountDirKey[bTeam*mode + nth] = CountDirKey[bTeam*mode + nth] + 1
			if CountDirKey[bTeam*mode + nth] >= 2 then
				s = string.format("%d %d",pAgent:GetPrevAction(), CountDirKey[bTeam*mode + nth])
				Out:DebugStr(s)
			end
			
		end
	end
end

function GenDirKeyNoEvade(pAgent, NextDir)

	angle = math.atan2(NextDir:GetZ(), NextDir:GetX())*ANGLE_Total/PI

	if angle>=22.5*1. and angle<22.5*3. then
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_7) -- 북서
	elseif angle>=22.5*3. and angle<22.5*5. then
		pAgent:SetDirKeyCode(GF_KEYCODE_LEFT)
	elseif angle>=22.5*5. and angle<22.5*7. then
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_1)
	elseif angle>=22.5*7.  or angle <= (-22.5*7.) then
		pAgent:SetDirKeyCode(GF_KEYCODE_DOWN)
	elseif angle >= (-22.5*7.) and angle < (-22.5*5.) then
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_3)
	elseif angle >= (-22.5*5.) and angle < (-22.5*3.) then
		pAgent:SetDirKeyCode(GF_KEYCODE_RIGHT)
	elseif angle >= (-22.5*3.) and angle < (-22.5*1.) then
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_9)
	else
		pAgent:SetDirKeyCode(GF_KEYCODE_UP)
	end
	mode = GetMode()
	bTeam = In:GetTeam(pAgent)
	nth = pAgent:Getnth()

	if pAgent:GetDirKeyCode() ~= pAgent:GetOldDirKeyCode() then -- bhcho 070514 잦은 방향 전환 방지
		state = In:GetState(pAgent)
--		if (state~=2) or (state==2 and FrameCount >= OldFrameCount+2) then
--		if (FrameCount >= OldFrameCount+1) and CountDirKey[bTeam*mode + nth] then
		if (FrameCount >= OldFrameCount+1) then
			Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false)
			Out:SendKeycode(pAgent, pAgent:GetDirKeyCode(), true)
			pAgent:SetOldDirKeyCode(pAgent:GetDirKeyCode())
			OldFrameCount = FrameCount		-- bhcho 070510 

			CountDirKey[bTeam*mode + nth] = CountDirKey[bTeam*mode + nth] + 1
			if CountDirKey[bTeam*mode + nth] >= 2 then
				s = string.format("%d %d",pAgent:GetPrevAction(), CountDirKey[bTeam*mode + nth])
				Out:DebugStr(s)
			end

		end
	end
end


function EvadeMove(pAgent, Dir)
	Team = In:GetTeam(pAgent)
	local pOppPlayer = {}
	if Team==0 then
		pOppPlayer = In:GetClosestAgentTeam(1, In:GetLocation(pAgent)) -- exception, location 정보 이상, 확인 필요
	else
		pOppPlayer = In:GetClosestAgentTeam(0, In:GetLocation(pAgent))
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

function stop(pAgent)
	if pAgent:GetOldDirKeyCode() ~= GF_KEYCODE_NONE then
		Out:MoveStop(pAgent)
	--	Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false)
		pAgent:SetOldDirKeyCode( GF_KEYCODE_NONE)
	end
end

function GetDefencePoint(pAgent)
	MarkAgent = GetAgentToMark(pAgent)

--[[
	AIPlayer = GetAIPlayer(pAgent)
	if AIPlayer~=nil then
		dist = In:GetDistance(AIPlayer, MarkAgent)
		if dist<DistChangeMark(In:GetEffPosition(pAgent)) then
			MarkAgent = GetAgentToMark(AIPlayer)
		end
	end
]]--
	hPlayer = GetHumanPlayer(pAgent) -- 확인 요청
	if hPlayer~=nil then
		dist = In:GetDistance(hPlayer, MarkAgent)
		if dist<DistChangeMark(In:GetEffPosition(pAgent)) then
			MarkAgent = GetAgentToMark(hPlayer)
		end
	end


	if MarkAgent~=nil then
		bLoc = In:GetLocation(MarkAgent)

		Point = bLoc -- 그냥 추적...	
	-- bhcho 070605 상대방 진로 막는 방향으로 수비 위치 조정
--[[
--		if IsAttachBall(MarkAgent)==false then
			if bLoc:GetZ() < Z_MiddleBorder and bLoc:GetZ() > - Z_MiddleBorder then
				Point = bLoc + SVector(DIST_Mark,0,0)
			elseif bLoc:GetZ() >= Z_MiddleBorder then
				Point = bLoc + SVector(DIST_Mark , 0 , - DIST_Mark)
			else
				Point = bLoc + SVector(DIST_Mark,0,DIST_Mark)
			end
--		else
--			Dir  = In:GetDirection(MarkAgent) -- 골대 Y좌표를 0으로 만들고, Normalize...
--			Point = bLoc + Dir:Normalize()
--		end
]]--
--[[
		Dir = In:GetGoalLocation()-bLoc -- bhcho 070627
		Dir:SetY(0)
		
		
		if In:GetEffPosition(MarkAgent)~=CENTER then
			if In:GetState(MarkAgent)~=STATE_MOVE then
				Point = bLoc - Dir:Normalize()*0.5
			else
				Point = bLoc + Dir:Normalize()
			end
		else
			x = bLoc:GetX()
			z = bLoc:GetZ()
--			if x>9 and z<2 and z>-2 then
				Point = bLoc + Dir:Normalize()*0.5
--			else
--				Point = bLoc + Dir:Normalize()*0.5
--			end
		end
				
		-- bhcho 070620 boundary check
		if Point:GetX()<0.5 then
			Point:SetX(0.5)
		end
		if Point:GetX()>11.5 then
			Point:SetX(11.5)
		end
		if Point:GetZ()<-6 then
			Point:SetZ(-6)
		end
		if Point:GetZ()>6 then
			Point:SetZ(6)
		end
		
		return Point
		
		]]--
		
--[[
		Vect = SVector(DistMark(In:GetEffPosition(pAgent)),0,0) -- bhcho 070709
		Dir = In:GetGoalLocation()-bLoc -- bhcho 070627
		ang = math.atan2(Dir:GetZ(), Dir:GetX())
		if In:GetState(MarkAgent)~=STATE_MOVE then
			Point = bLoc + Vect:RotateAboutGlobalY(ang)
		else
			Point = bLoc + Vect:RotateAboutGlobalY(ang)*1.5
		end
]]--
		Vect = SVector(DistMark(In:GetEffPosition(pAgent)),0,0) -- bhcho 070709
		Dir = In:GetGoalLocation()-bLoc -- bhcho 070627
		if In:GetState(MarkAgent)~=STATE_MOVE then
			Point = Point+Dir:Normalize()*DistMark(In:GetEffPosition(pAgent))		
		else
			Point = Point+Dir:Normalize()*DistMark(In:GetEffPosition(pAgent))*1.5		
		end

		return Point
	end
	return nil
end

-- FSM 조건
function IsAttachBall(pAgent)
	ret = In:IsAttachBall(pAgent)
	return ret
end

function HaveToMove(pAgent)
	NextDir = In:GetNextDirection(pAgent)
	if NextDir:Length()>=DistMinMove(In:GetEffPosition(pAgent)) then
		return true
	end
	return false
end

--[[function CanShoot(pAgent, prob)
	if In:GetShootProb(pAgent)>prob then
		return true
	end
	return false
end ]]-- -- 070516 fabien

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

function IsRimDistanceLT(pAgent, distance)
	aLoc = In:GetLocation(pAgent)
	bLoc = In:GetGoalLocation()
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
	
--	if In:IsNoGoal()==true and IsRimDistanceLT(pAgent, Dist_Rebound())==true then
	if IsNoGoal==2 and IsRimDistanceLT(pAgent, Dist_Rebound())==true then
	
		bLoc = In:GetBallLocation()
		aLoc = In:GetLocation(pAgent)
		diffVect = aLoc-bLoc
		
		bX = bLoc:GetX()
		bY = bLoc:GetY()
		bZ = bLoc:GetZ()
		if bY >= y_ReboundBall() and bY<=y_ReboundBall()+2.0 and bX>=x_ReboundBall() and bX<=x_ReboundBall()+1.0 and bZ>=z_ReboundBall() and bZ<=z_ReboundBall()+2.0 then
--			Out:DebugStr("here!!!!!!!!!!!!!!!!")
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
	local pOppPlayer = {}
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
	Player = In:GetAgent3PointRegion(In:GetTeam(pAgent))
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

function FindInterruptPlayer(pAgent, NextDir) -- bhcho 070613
	-- Input 함수 요청 (pAgent의 위치에서 NextDir 방향에 있는 상대편 agent 리턴, 없으면 nil
--[[	
	Team = In:GetTeam(pAgent)
	local pOppPlayer = {}

	if Team==0 then
		pOppPlayer = In:GetClosestAgentTeam(1, In:GetLocation(pAgent))
	else
		pOppPlayer = In:GetClosestAgentTeam(0, In:GetLocation(pAgent))
	end

	pLoc = In:GetLocation(pAgent)
	pOppLoc = In:GetLocation(pOppPlayer)
	
	if In:CheckAgentLocationByLocation(NextDir, In:GetLocation(pAgent), pOppPlayer)==true then
		return pOppPlayer
	end
	return nil
	]]--

	Team = In:GetTeam(pAgent)
	local pOppPlayer = {}
	i = 0
	while i<2 do
		if Team==0 then
			pOppPlayer = In:GetClosestAgentTeam(1, In:GetLocation(pAgent))
		else
			pOppPlayer = In:GetClosestAgentTeam(0, In:GetLocation(pAgent))
		end

		pLoc = In:GetLocation(pAgent)
		pOppLoc = In:GetLocation(pOppPlayer)
		
		c = 1
		if i==0 and In:IsDefence(pAgent)==true then
			MarkAgent = GetAgentToMark(pAgent)
			if MarkAgent:Getnth()==pOppPlayer:Getnth() then
				c = 0	
			end
		end
		
		if c==1 and In:CheckAgentLocationByLocation(NextDir, In:GetLocation(pAgent), pOppPlayer)==true then
			return pOppPlayer
		end

		if Team==0 then
			Team=1
		else
			Team = 0
		end
		i = i+1
	end
	return nil
end

function GetMode()
	i=1
	while i<=3 do
		pAgent = In:GetAgentByID(i) -- bhcho 070828
--		pAgent = In:GetAgentByIndex(0, i) -- bhcho 070828
		if pAgent==nil then
			return i - 1
		end
		i = i+ 1
	end
	
	
	return i -1
end

function PositionGroup(pos)

	if pos==CENTER then
		return CENTER
	elseif pos==FORWARD or pos==POWR_FORWARD or pos==SMAL_FORWARD then
		return FORWARD
	else
		return GUARD
	end
end

function FindMax(ProbArr)
	len = table.getn(ProbArr)
	max = 0
	index = 0
	i = 1
	while i<=len do
		if ProbArr[i]>max then
			max = ProbArr[i]
			index = i
		end
		i = i+1
	end

	return max, index
end

function RandomDecision(ProbArr)
	len = table.getn(ProbArr)
	i = 1
	sum = 0
	while i<=len do
		sum = sum + ProbArr[i]
		i = i+1
	end

	ran = math.random(0,sum-1)

	i=1
	sum = 0
	while i<=len do
		sum = sum + ProbArr[i]
		if sum>ran then
			return i
		end
		i = i+1
	end
	
	return len
end

function GetShootAreaPosition(pAgent)
	pos = PositionGroup(In:GetEffPosition(pAgent))

	GoalLoc = In:GetGoalLocation()
	aLoc = In:GetLocation(pAgent)

	diffVec = GoalLoc-aLoc
	diff = diffVec:Length()
	
	if pos==CENTER then
		ret = math.abs(1-diff)+1
	elseif pos==FORWARD then
		ret = math.abs(4-diff)+1
	else
		ret = math.abs(6-diff)+1
	end
	
	return ret
end

function GetNextLocation(pos)

	if pos==CENTER then
		rnd = math.random()
		if rnd<=1.0 then
			return GetGoalZone()			
		else
			return GetMiddleZone()
		end
	elseif pos==FORWARD then
		rnd = math.random()
		if rnd<0.3 then
			return GetGoalZone()			
		elseif rnd<0.9 then
			return GetMiddleZone()
		else
			return GetThreePointZone()
		end
	else
		rnd = math.random()
		if rnd<0.1 then
			return GetGoalZone()			
		elseif rnd<0.2 then
			return GetMiddleZone()
		else
			return GetThreePointZone()
		end
	end	
end

function GetGoalZone()
	loc = SVector(0,0,0)
--	loc:SetX(math.random(9,12))
--	loc:SetZ(math.random(-2,2))
	loc:SetX(math.random(GZMinX,GZMaxX))
	loc:SetZ(math.random(GZMinZ,GZMaxZ))
	return loc
end

function GetMiddleZone()
	loc = SVector(0,0,0)
--	loc:SetX(math.random(6,12))
	loc:SetX(math.random(MZMinX,MZMaxX))
--	if loc:GetX()<9 then
	if loc:GetX()<GZMinX then
--		loc:SetZ(math.random(-4,4))
		loc:SetZ(math.random(MZMinZ,MZMaxZ))
	else
		if math.random()<0.5 then
--			loc:SetZ(math.random(-4,-2))
			loc:SetZ(math.random(MZMinZ,GZMinZ))
		else
--			loc:SetZ(math.random(2,4))
			loc:SetZ(math.random(GZMaxZ,MZMaxZ))
		end
	end
	
	return loc
end

function GetThreePointZone()
	loc = SVector(0,0,0)
--	loc:SetX(math.random(3,12))
	loc:SetX(math.random(TZMinX,TZMaxX))
--	if loc:GetX()<6 then
	if loc:GetX()<MZMinX then
--		loc:SetZ(math.random(-6,6))
		loc:SetZ(math.random(TZMinZ,TZMaxZ))
	else
		if math.random()<0.5 then
--			loc:SetZ(math.random(-6,-4))
			loc:SetZ(math.random(TZMinZ,MZMinZ))
		else
--			loc:SetZ(math.random(4,6))
			loc:SetZ(math.random(MZMaxZ,TZMaxZ))
		end
	end
	
	return loc
end

function GetGoalDistance(pAgent)
	gLoc = In:GetGoalLocation()
	aLoc = In:GetLocation(pAgent)
	
	diffVect = aLoc-gLoc
	return diffVect:Length()
end

function GetAgentToMark(pAgent) -- bhcho 070620
  return In:GetAgentToMark(pAgent)	
  
  
--	mode = GetMode()
--	bTeam = In:GetTeam(pAgent)
--
--	bOppTeam = 0
--	if bTeam==0 then
--		bOppTeam = 1
--	end
--
--	SortIndex = GetSortIndex(pAgent)
--	if bTeam==0 then
--		return away_agent_list[Marker.home[SortIndex]]
--	else
--		return home_agent_list[Marker.away[SortIndex]]
--	end
	
end

-- bhcho 070619
CenterAI = {pos = CENTER, AgentProfile = {}, EditProfile_Patterns={}}
ForwardAI = {pos = FORWARD, AgentProfile = {}, EditProfile_Patterns={}}
GuardAI = {pos = GUARD, AgentProfile = {}, EditProfile_Patterns={}}

function CenterAI:new(initval)
     initval = initval or {}
     setmetatable(initval, self)
     self.__index = self
     return initval
end

function ForwardAI:new(initval)
     initval = initval or {}
     setmetatable(initval, self)
     self.__index = self
     return initval
end

function GuardAI:new(initval)
     initval = initval or {}
     setmetatable(initval, self)
     self.__index = self
     return initval
end

function comp_agent(pAgent1, pAgent2)
	loc1 = In:GetLocation(pAgent1)
	loc2 = In:GetLocation(pAgent2)
	if loc1:GetZ() < loc2:GetZ() then
		return true
	end
	return false
end

function comp_agent_rev(pAgent1, pAgent2)
	loc1 = In:GetLocation(pAgent1)
	loc2 = In:GetLocation(pAgent2)
	if loc1:GetZ() > loc2:GetZ() then
		return true
	end
	return false
end

function AllocMark()
	MakeAgentList()
	mode = GetMode()
	pOwner = In:GetAttachBallPlayer()
	bOppTeam = In:GetTeam(pOwner)

	home_agent_pos = {}
	away_agent_pos = {}

	bTeam = 0 -- 수비팀
	if bOppTeam==0 then
		bTeam=1
	end
------------------------------------------
	i = 1
	while i <= mode do
		home_agent_pos[i] = PositionGroup(In:GetPosition(home_agent_list[i]))
		away_agent_pos[i] = PositionGroup(In:GetPosition(away_agent_list[i]))
		i = i + 1
	end
------------------------------------------		
	i = 1
	MarkTableIndex[bTeam+1] = 0
	while i <= mode do
		if bTeam==0 then		
			MarkTableIndex[bTeam+1]  = MarkTableIndex[bTeam+1] + away_agent_pos[i]*math.pow(3,(i-1))
			MarkTableIndex[bTeam+1]  = MarkTableIndex[bTeam+1] + home_agent_pos[i]*math.pow(3,(i-1)+mode)
		else
			MarkTableIndex[bTeam+1]  = MarkTableIndex[bTeam+1] + home_agent_pos[i]*math.pow(3,(i-1))
			MarkTableIndex[bTeam+1]  = MarkTableIndex[bTeam+1] + away_agent_pos[i]*math.pow(3,(i-1)+mode)
		end
		i = i + 1
	end
	if (MarkTableIndex[bTeam+1]>728 and mode==3) or (MarkTableIndex[bTeam+1]>80 and mode==2) then
		Out:Debug("error")
		MarkTableIndex[bTeam+1] = 0
	end
	if mode==3 then
		if bTeam==0 then
--			Out:Debug(MarkTableIndex[bTeam+1])
--			Marker.home = MarkTable_3on3[MarkTableIndex[bTeam+1]]
			a = MarkTable_3on3[MarkTableIndex[bTeam+1]]
			Marker.home[1] = a[1]
			Marker.home[2] = a[2]
			Marker.home[3] = a[3]
--			s = string.format("home: %d %d %d", Marker.home[1], Marker.home[2], Marker.home[3])
--			Out:DebugStr(s)
		else
--			Out:Debug(MarkTableIndex[bTeam+1])
--			Marker.away = MarkTable_3on3[MarkTableIndex[bTeam+1]]
			a = MarkTable_3on3[MarkTableIndex[bTeam+1]]
			Marker.away[1] = a[1]
			Marker.away[2] = a[2]
			Marker.away[3] = a[3]
-- 			s = string.format("away: %d %d %d", Marker.away[1], Marker.away[2], Marker.away[3])
--			Out:DebugStr(s)
		end
	elseif mode==2 then
		if bTeam==0 then
--			Marker.home = MarkTable_2on2[MarkTableIndex[bTeam+1]]
			a = MarkTable_2on2[MarkTableIndex[bTeam+1]]
			Marker.home[1] = a[1]
			Marker.home[2] = a[2]
		else
--			Marker.away = MarkTable_2on2[MarkTableIndex[bTeam+1]]
			a = MarkTable_2on2[MarkTableIndex[bTeam+1]]
			Marker.away[1] = a[1]
			Marker.away[2] = a[2]
		end
	else
		if bTeam==0 then
			Marker.home[0] = 1
		else
			Marker.away[0] = 1
		end
	end
	
	i = 1
	while i<=mode do -- 경기중 공수 교대를 위해 
		if bTeam==0 then
			Marker.away[Marker.home[i]] = i
		else
			Marker.home[Marker.away[i]] = i
		end
		i = i + 1
	end


	table.sort(home_agent_list,comp_agent_rev)
	table.sort(away_agent_list,comp_agent_rev)

--[[	if bTeam==0 then
		s = string.format("%d %d %d",Marker.home[1],Marker.home[2],Marker.home[3])
		Out:DebugStr(s)
		s = string.format("%d %d %d",Marker.away[1],Marker.away[2],Marker.away[3])
		Out:DebugStr(s)
	else
		s = string.format("%d %d %d",Marker.away[1],Marker.away[2],Marker.away[3])
		Out:DebugStr(s)
		s = string.format("%d %d %d",Marker.home[1],Marker.home[2],Marker.home[3])
		Out:DebugStr(s)
	end
]]--
end

function MakeAgentList()
	mode = GetMode()
	i = 1
	while i<=mode do
		home_agent_list[i] = In:GetAgentByID(i) -- bhcho	070828
		away_agent_list[i] = In:GetAgentByID(i+5) -- bhcho	070828
--		home_agent_list[i] = In:GetAgentByIndex(0, i) -- bhcho	070828
--		away_agent_list[i] = In:GetAgentByIndex(1, i) -- bhcho	070828
		i = i + 1
	end
	table.sort(home_agent_list, comp_agent)
	table.sort(away_agent_list, comp_agent)
end

function GetSortIndex(pAgent)
	bTeam = In:GetTeam(pAgent)
	mode = GetMode()
	i = 1
	nth = pAgent:Getnth()
	if bTeam==0 then
		while i<= mode do
			sAgent = home_agent_list[i]
			if sAgent:Getnth()==nth then
				return i
			end
			i = i+1
		end
	else
		while i<= mode do
			sAgent = away_agent_list[i]
			if sAgent:Getnth()==nth then
				return i
			end
			i = i+1
		end
	end
	return 0
end

function CheckWarmUpTime()
	if TurnFrame+TIME_WarmUp >= FrameCount or FrameCount<TIME_WarmUp then
		return true
	end
	return false
end

function GenEffectivePosition() -- bhcho 070622
	nCenter, nForward, nGuard = CountPosition(0)
	AllocEffectivePosition(nCenter, nForward, nGuard, 0)
	nCenter, nForward, nGuard = CountPosition(1)
	AllocEffectivePosition(nCenter, nForward, nGuard, 1)
end

function CountPosition(bTeam)
	nCenter = 0
	nForward = 0
	nGuard = 0
	mode = GetMode()
	i = 1
	while i<=mode do
		pAgent = In:GetAgentByID(i+bTeam*5) -- bhcho 070828
--		pAgent = In:GetAgentByIndex(bTeam, i) -- bhcho 070828
		pos = PositionGroup(In:GetPosition(pAgent))
		if pos==CENTER then
			nCenter = nCenter+1
		elseif pos==FORWARD then
			nForward = nForward + 1
		else
			nGuard = nGuard + 1
		end
		i = i + 1
	end
	return nCenter, nForward, nGuard
end

function CountEffPosition(bTeam)
	nCenter = 0
	nForward = 0
	nGuard = 0
	mode = GetMode()
	i = 1
	while i<=mode do
		pAgent = In:GetAgentByID(i+bTeam*5) -- bhcho 070828
--		pAgent = In:GetAgentByIndex(bTeam, i) -- bhcho 070828
		pos = PositionGroup(In:GetEffPosition(pAgent))
		if pos==CENTER then
			nCenter = nCenter+1
		elseif pos==FORWARD then
			nForward = nForward + 1
		else
			nGuard = nGuard + 1
		end
		i = i + 1
	end
	return nCenter, nForward, nGuard
end


function AllocEffectivePosition(nCenter, nForward, nGuard, bTeam)
	if nCenter==3 then
		pAgent = FindFirstAgentByPosition(bTeam, CENTER)
		if pAgent~=nil then
			Out:SetEffPosition(pAgent, FORWARD)
		end
	elseif nForward==3 then
		pAgent = FindFirstAgentByPosition(bTeam, FORWARD)
		if pAgent~=nil then
			Out:SetEffPosition(pAgent, CENTER)
		end
	elseif nForward==2 and nGuard==1 then
		pAgent = FindFirstAgentByPosition(bTeam, FORWARD)
		if pAgent~=nil then
			Out:SetEffPosition(pAgent, CENTER)
		end
	elseif nGuard==3 then
		pAgent = FindFirstAgentByPosition(bTeam, GUARD)
		if pAgent~=nil then
			Out:SetEffPosition(pAgent, FORWARD)
		end
	elseif nForward==1 and nGuard==2 then
		pAgent = FindFirstAgentByPosition(bTeam, FORWARD)
		if pAgent~=nil then
			Out:SetEffPosition(pAgent, CENTER)
		end
	end
end

function FindFirstAgentByPosition(bTeam, position)
	mode = GetMode()
	i = 1
	while i<=mode do
		pAgent = In:GetAgentByID(i+bTeam*5) -- bhcho 070828
--		pAgent = In:GetAgentByIndex(bTeam, i) -- bhcho 070828
		pos = PositionGroup(In:GetPosition(pAgent))
		if In:IsAICharacter(pAgent) and pos==position then
			return pAgent
		end
		i = i + 1
	end
	return nil
end

function FindOtherAgentByPosition(bTeam, pAgent)
	mode = GetMode()
	i = 1
	position = PositionGroup(In:GetEffPosition(pAgent))
	while i<=mode do
		oAgent = In:GetAgentByID(i+bTeam*5) -- bhcho 070828
--		oAgent = In:GetAgentByIndex(bTeam, i) -- bhcho 070828
		pos = PositionGroup(In:GetEffPosition(oAgent))
		if pos==position and pAgent:Getnth()~=oAgent:Getnth() then
			return oAgent
		end
		i = i + 1
	end
	return nil
end


function CheckDistanceCondition(pAgent, nLoc)
	mode = GetMode()
	if mode~=3 then
		return true
	end
	
	bTeam = In:GetTeam(pAgent)
	nCenter, nForward, nGuard = CountEffPosition(bTeam)
	if nCenter==2 or nForward==2 or nGuard==2 then
		oAgent = FindOtherAgentByPosition(bTeam, pAgent)
		if oAgent~=nil then
			-- 거리 검사......
			oLoc = In:GetLocation(oAgent)
			diff = nLoc - oLoc
			len = diff:Length()
			if nCenter==2 and len < 1 and len > 2 then
				return false
			end
			if nForward==2 and len < 3 and len > 5 then
				return false
			end
			if nGuard==2 and len < 4 and len > 6 then
				return false
			end
		end
	else
		MinDist = GetMinDistance(pAgent, nLoc)
		if MinDist<=1.5 then
			return false
		end
	end
	return true
end

function GetHumanPlayer(pAgent)
	mode = GetMode()
	i=1
	bTeam = In:GetTeam(pAgent)
	while i<=mode do
		iAgent = In:GetAgentByID(i+bTeam*5) -- bhcho 070828
--		iAgent = In:GetAgentByIndex(bTeam, i) -- bhcho 070828
		if In:IsAICharacter(iAgent)==false then
			return iAgent
		end
		i = i + 1
	end
	return nil
end

function GetMinDistance(pAgent, nLoc)
	MinDist = 100
	mode = GetMode()
	i=1
	bTeam = In:GetTeam(pAgent)
	while i<=mode do
		iAgent = In:GetAgentByID(i+bTeam*5) -- bhcho 070828
--		iAgent = In:GetAgentByIndex(bTeam, i) -- bhcho 070828
		if iAgent:Getnth()~=pAgent:Getnth() then
			iLoc = In:GetLocation(iAgent)
			diff = nLoc - iLoc
			dist = diff:Length()
			
			if dist<MinDist then
				MinDist = dist
			end
		end
		i = i+1
	end
	return MinDist
end
function MarkRebound(pAgent)
	if IsNoGoal==3 then
		aLoc = In:GetLocation(pAgent)
		bLoc = In:GetBallLocation()
		bY = bLoc:GetY()
		Team = In:GetTeam(pAgent)

		local MarkAgent = {}
		if Team==0 then
			MarkAgent = In:GetClosestAgentTeam(1,aLoc) 
		else
			MarkAgent = In:GetClosestAgentTeam(0,aLoc) 
		end

		if In:GetDistance(pAgent, MarkAgent)<1.0 then
			state = In:GetState(MarkAgent)
			if (state==STATE_REBOUND or MarkAgent:GetPrevAction()==REBOUND) then -- and bY >= (Pos_y_ReboundBall(In:GetPosition(pAgent)))-0.3  then
				return MAX_Prob
			end
					
		end
	end

	return 0
end

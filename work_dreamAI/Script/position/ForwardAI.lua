pForwardAI = ForwardAI:new()

function ForwardAI:Attack(pAgent)
	local Prob={}
	Prob[1] = self:AttackShoot(pAgent)
	Prob[2] = self:AttackPass(pAgent)
	Prob[3] = self:AttackMoveToShootArea(pAgent)
	Prob[4] = self:AttackBreakThrough(pAgent)
	Prob[5] = self:AttackMoveRebound(pAgent)
	Prob[6] = self:AttackMoveTo3Point(pAgent)
	Prob[7] = self:AttackFake(pAgent)
	Prob[8] = self:AttackStandToShoot(pAgent)
	Prob[9] = self:AttackBackDown(pAgent)
	Prob[10] = self:AttackDoubleClutch(pAgent)
	max, index = FindMax(Prob)
	if max<1 then
		DefaultAction(pAgent)
	else
		self:Decision(pAgent, AttackDecision, Prob)
	end
end

function ForwardAI:Common(pAgent)
	local Prob={}
	Prob[1] = self:CommonCatch(pAgent)
	Prob[2] = self:CommonRebound(pAgent)
	Prob[3] = self:CommonMoveRebound(pAgent)
	max, index = FindMax(Prob)
	if max<1 then
		DefaultAction(pAgent)
	else
		self:Decision(pAgent, CommonDecision, Prob)
	end
end

function ForwardAI:Offence(pAgent)
	local Prob={}
	Prob[1] = self:OffenceMoveO(pAgent)
	Prob[2] = self:OffenceCallPass(pAgent)
	Prob[3] = self:OffenceMoveTo3Point(pAgent)
	Prob[4] = self:OffenceRebound(pAgent)
	max, index = FindMax(Prob)
	if max<1 then
		DefaultAction(pAgent)
	else
		self:Decision(pAgent, OffenceDecision, Prob)
	end
end

function ForwardAI:Defence(pAgent)
	local Prob={}
	Prob[1] = self:DefenceStealIn(pAgent)
	Prob[2] = self:DefenceBlock(pAgent)
	Prob[3] = self:DefenceMoveMark(pAgent)
	Prob[4] = self:DefenceMoveRebound(pAgent)
	Prob[5] = self:DefenceFaceUp(pAgent)
	Prob[6] = self:DefenceDisturb(pAgent)
	Prob[7] = self:DefenceRebound(pAgent)
	max, index = FindMax(Prob)

	if max<1 then
		DefaultAction(pAgent)
	else
		self:Decision(pAgent, DefenceDecision, Prob)
	end
end

------------------------------------------------------
---- Attack 관련 패턴

function ForwardAI:AttackP1(pAgent)
	aLoc = In:GetLocation(pAgent)
	if In:IsBallClear()==true and CheckWarmUpTime()==false and In:GetViolationTime()<17 and aLoc:GetX()<=10.5 and GetGoalDistance(pAgent)>=DistMinShoot(self.pos) and GetGoalDistance(pAgent)<=DistMaxShoot(self.pos) then
		sp = In:GetShootProb(pAgent)
		if sp <= Pos_Prob_MaxCanShoot(self.pos) then
			ret = sp/Pos_Prob_MinCanShoot(self.pos)
			return ret
		end
	end
	return 0
end

function ForwardAI:AttackP2(pAgent)
	if GetMode()==1 then
		return 0
	end

	if In:GetPassRequestAgent(pAgent)~=nil and pAgent:GetPrevAction()~=STANDTOSHOOT then
		return MAX_Prob
	end
	return 0
end

function ForwardAI:AttackP3(pAgent)
	if In:IsBallClear()==true and pAgent:GetPrevAction()~=STANDTOSHOOT then
		ProbCannotShoot = (100-In:GetShootProb(pAgent))/Pos_Prob_MinCanShoot(self.pos)
		return ProbCannotShoot*GetShootAreaPosition(pAgent)
	end
	return 0
end

function ForwardAI:AttackP4(pAgent)
	Team = In:GetTeam(pAgent)
	local MarkAgent = {}
	if Team==0 then
		MarkAgent = In:GetClosestAgentTeam(1,In:GetLocation(pAgent)) 
	else
		MarkAgent = In:GetClosestAgentTeam(0,In:GetLocation(pAgent)) 
	end

	if In:CheckAgentLocation(pAgent, MarkAgent)==true and pAgent:GetPrevAction()~=STANDTOSHOOT then
--[[
		aLoc = In:GetLocation(pAgent)
		mLoc = In:GetLocation(MarkAgent)
		diffVect = aLoc-mLoc
		DistMarkAgent = diffVect:Length()
]]--
		DistMarkAgent = In:GetDistance(pAgent, MarkAgent)
		BreakThroughDist = math.max(math.min(DistMarkAgent,2*DIST_BreakThrough-DistMarkAgent),0)
		return self:AttackP3(pAgent)*BreakThroughDist
	end
	return 0
end

function ForwardAI:AttackP5(pAgent)
	return self:AttackP1(pAgent)
end

function ForwardAI:AttackP6(pAgent) -- bhcho 070613 마크 거리
	aLoc = In:GetLocation(pAgent)

	if In:IsBallClear()==true and CheckWarmUpTime()==false then
		iPlayer = In:GetInterruptCharacter(pAgent)
		if iPlayer~=nil then
			return 0
		end
		if aLoc:GetX()<=10.5 and GetGoalDistance(pAgent)>=DistMinShoot(self.pos) and GetGoalDistance(pAgent)<=DistMaxShoot(self.pos) then
			return MAX_Prob
		end
	end
	
	return 0
end

function ForwardAI:AttackP7(pAgent)
	if In:GetViolationTime() < TIME_ViolShoot then
		return MAX_Prob
	end
	return 0
end

function ForwardAI:AttackP8(pAgent)
	if GetMode()==1 then
		return 0
	end

	if pAgent:GetPrevAction()==MOVETOSHOOTAREA and HasMoved(pAgent)==false and pAgent:GetPrevAction()~=STANDTOSHOOT then
		return MAX_Prob
	end
	return 0
end

function ForwardAI:AttackP9(pAgent)
	if GetMode()==1 then
		return 0
	end

	FarAgent = In:GetFarAgentRim(In:GetTeam(pAgent))

--	if In:IsBallClear()==false and IsAgent3PointRegion(pAgent)==true and pAgent:GetPrevAction()~=STANDTOSHOOT then
	if In:IsBallClear()==false and FarAgent:Getnth()~=pAgent:Getnth() then
		return MAX_Prob
	end
	return 0
end

function ForwardAI:AttackP10(pAgent)
	state = In:GetBallState()
	if state==BALLSTATE_SHOOT and pAgent:GetPrevAction()~=STANDTOSHOOT then
		Team = In:GetTeam(pAgent)
		ClosestAgent = In:GetClosestAgentTeam(Team, In:GetGoalLocation())
		if ClosestAgent:Getnth()==pAgent:Getnth() then
			return MAX_Prob
		end
	end
	return 0
end

function ForwardAI:AttackP11(pAgent)
	if GetMode()==1 then
		return 0
	end

--	return math.random(0,5)
	if In:IsOneGo(pAgent)==true and pAgent:GetPrevAction()~=STANDTOSHOOT then
		return MAX_Prob
	end
	return 0
end

function ForwardAI:AttackP12(pAgent)
	if In:IsBallClear()==false then
--		FarAgent = In:GetFarAgentRim(In:GetTeam(pAgent))
--		if FarAgent:Getnth()==pAgent:Getnth() then
			return MAX_Prob
--		end
	end
	return 0
end

function ForwardAI:AttackP13(pAgent)
	if pAgent:GetPrevDecision()~=AttackDecision and In:IsBallClear()==true and (In:GetState(pAgent)<STATE_SHOOT or In:GetState(pAgent)>STATE_GOSHOOT) then
		return self:AttackP6(pAgent)
--		return self:AttackP1(pAgent)
	end
	return 0
end

function ForwardAI:AttackP14(pAgent)
	if pAgent:GetPrevAction()==STANDTOSHOOT then
		return MAX_Prob
	end
	
	return 0
end

function ForwardAI:AttackP15(pAgent)
	aLoc = In:GetLocation(pAgent)
	if In:IsBallClear()==true and pAgent:GetPrevAction()~=STANDTOSHOOT then
		Team = In:GetTeam(pAgent)
		local MarkAgent = {}
		if Team==0 then
			MarkAgent = In:GetClosestAgentTeam(1,aLoc) 
		else
			MarkAgent = In:GetClosestAgentTeam(0,aLoc) 
		end
		
		gDist = GetGoalDistance(pAgent)
		
		if gDist<5 and gDist>3 and In:GetDistance(pAgent, MarkAgent)<DIST_BackDown and In:CheckAgentLocationByLocation(In:GetGoalLocation()-aLoc, aLoc, MarkAgent)==true then
			return MAX_Prob
		end
	end
	return 0

end

function ForwardAI:AttackP16(pAgent)
	if In:GetViolationTime() < TIME_ViolShoot and In:CheckSkill(pAgent, SKILL_DBCLUTCH) and pAgent:GetPrevAction()~=STANDTOSHOOT then
		return MAX_Prob
	end
	return 0
end

function ForwardAI:AttackP17(pAgent)
	if In:IsBallClear()==true and In:IsOneGo(pAgent)==true and self:AttackP1(pAgent)>=0 and CheckWarmUpTime()==false and GetGoalDistance(pAgent)<=DistMaxShoot(self.pos) then
		return MAX_Prob
	end
	return 0

end

function ForwardAI:AttackP18(pAgent)
	if 	In:IsBallClear()==true and pAgent:GetPrevAction()==FAKE and CheckWarmUpTime()==false and GetGoalDistance(pAgent)<=DistMaxShoot(self.pos) then
		return MAX_Prob/2
	end
	return 0
end

------------------------------------------------------
---- Common 관련 패턴

function ForwardAI:CommonP1(pAgent)
	if In:IsNoGoal()==false then
		BalllOwner = In:GetAttachBallPlayer()
		if BallOwner ~= nil then
			return 0
		else
			Team = In:GetTeam(pAgent)
			BallLoc = In:GetBallLocation()
			pClosestAgent = In:GetClosestAgentTeam(Team, BallLoc)
			
			if pClosestAgent~=nil and pClosestAgent:Getnth()==pAgent:Getnth() then
				return MAX_Prob
			end
		end
	end
	return 0
end

function ForwardAI:CommonP2(pAgent) -- CanRebound
--	if IsNoGoal==3 and IsRimDistanceLT(pAgent, Dist_Rebound())==true then
	if IsNoGoal==3 then

		BallLoc = In:GetBallLocation()
		Team = In:GetTeam(pAgent)
		pClosestAgent = In:GetClosestAgentTeam(Team, BallLoc)
		
		if pClosestAgent~=nil and pClosestAgent:Getnth()==pAgent:Getnth() then
	
		bLoc = In:GetBallLocation()
		aLoc = In:GetLocation(pAgent)
		diffVect = aLoc-bLoc
		
		bX = bLoc:GetX()
		bY = bLoc:GetY()
		bZ = bLoc:GetZ()
--		if bY >= Pos_y_ReboundBall(self.pos) and bY<=Pos_y_ReboundBall(self.pos)+0.5 and bX>=Pos_x_ReboundBall(self.pos) and bX<=Pos_x_ReboundBall(self.pos)+2.0 and bZ>=Pos_z_ReboundBall(self.pos) and bZ<=Pos_z_ReboundBall(self.pos)+2.0 then -- bhcho 070625
		if bY >= Pos_y_MinReboundBall(self.pos) and bY<=Pos_y_MaxReboundBall(self.pos) and diffVect:Length()<Pos_Dist_MaxRebound(self.pos) and diffVect:Length()>=Pos_Dist_MinRebound(self.pos) then -- bhcho 070626
--			Out:DebugStr("here!!!!!!!!!!!!!!!!")
			return DIST_MaxRebound/(diffVect:Length()+1)
		end
		
		end
	end

	return 0
end

function ForwardAI:CommonP3(pAgent)
	if In:IsNoGoal()==true and IsNoGoal~=3 then
		return MAX_Prob
	end
	return 0
end

function ForwardAI:CommonP4(pAgent)
	return MarkRebound(pAgent)
end


------------------------------------------------------
---- Offence 관련 패턴

function ForwardAI:OffenceP1(pAgent)
	if In:IsBallClear()==true then
		NextDir = In:GetNextDirection(pAgent)
	--	NextDir = GetNextLocation(In:GetEffPosition(pAgent))
		loc = In:GetLocation(pAgent)
		diffVect = NextDir-loc
		diff = diffVect:Length()
		return diff/0.1
	end
	return 0
end

function ForwardAI:OffenceP2(pAgent)
	FarAgent = In:GetFarAgentRim(In:GetTeam(pAgent))
	
	if In:IsBallClear()==false and FarAgent:Getnth()~=pAgent:Getnth() then
		return MAX_Prob
	end
	return 0
end

function ForwardAI:OffenceP3(pAgent)
	Owner = In:GetAttachBallPlayer()
	Team = In:GetTeam(pAgent)
	local MarkAgent = {}
	if Team==0 then
		MarkAgent = In:GetClosestAgentTeam(1,In:GetLocation(pAgent)) 
	else
		MarkAgent = In:GetClosestAgentTeam(0,In:GetLocation(pAgent)) 
	end
	if Owner~=nil and MarkAgent~=nil then
--[[
		aLoc = In:GetLocation(pAgent)
		bLoc = In:GetLocation(MarkAgent)
		diffVect = aLoc-bLoc
		diff = diffVect:Length()
	]]--
		diff = In:GetDistance(pAgent, MarkAgent)
		return In:GetShootProb(pAgent)/(In:GetShootProb(Owner)+1)*(diff+1)/DistMaxMark(self.pos) -- 확인
	end
	return 0
end

function ForwardAI:OffenceP4(pAgent)
	if In:IsBallClear()==false then
		FarAgent = In:GetFarAgentRim(In:GetTeam(pAgent))
		if FarAgent:Getnth()==pAgent:Getnth() then
			return MAX_Prob
		end
	end
	return 0
end

function ForwardAI:OffenceP5(pAgent)
	return MarkRebound(pAgent)
end
------------------------------------------------------
---- Defence 관련 패턴

function ForwardAI:DefenceP1(pAgent)
--	return In:GetStealProb(pAgent)/Pos_Prob_CanSteal(self.pos)
	MarkAgent = GetAgentToMark(pAgent) 
	state = In:GetState(MarkAgent)
	dist = In:GetDistance(pAgent, MarkAgent)
	if In:IsAttachBall(MarkAgent)==true and state~=STATE_MOVE and not (state>=STATE_SHOOT and state<=STATE_GOSHOOT) and dist<=DistMaxSteal(self.pos) and dist>=DistMinSteal(self.pos)then
		sp = In:GetStealProb(pAgent)
		if sp >= Pos_Prob_MinCanSteal(self.pos) and sp <= Pos_Prob_MaxCanSteal(self.pos) then
			return MAX_Prob
		end
	end
	return 0
end

function ForwardAI:DefenceP2(pAgent)
	Owner = In:GetAttachBallPlayer()

	Team = In:GetTeam(pAgent)
	if Owner~=nil then

		ClosestAgent = In:GetClosestAgentTeam(Team, In:GetLocation(Owner))

		state = In:GetState(Owner)
		dist = In:GetDistance(pAgent, ClosestAgent)
		if ClosestAgent:Getnth()==pAgent:Getnth() and dist<DistMaxBlock(self.pos) and dist>=DistMinBlock(self.pos) and state>=STATE_SHOOT and state<=STATE_GOSHOOT then
			bp = In:GetBlockProb(pAgent)
			if bp <= Pos_Prob_MaxCanBlock(self.pos) then
				return bp/Pos_Prob_MinCanBlock(self.pos)
			end
		end
	end
	return 0
end

function ForwardAI:DefenceP3(pAgent)
	MarkAgent = GetAgentToMark(pAgent) 
--[[
	aLoc = In:GetLocation(pAgent)
	bLoc = In:GetLocation(MarkAgent)

	diffVect = aLoc-bLoc
	diff = diffVect:Length()
]]--
	diff = In:GetDistance(pAgent, MarkAgent)
	return (diff+1)/DistMaxMark(self.pos)

end

function ForwardAI:DefenceP4(pAgent)
	state = In:GetBallState()
	if state==BALLSTATE_SHOOT then
		Team = In:GetTeam(pAgent)
		ClosestAgent = In:GetClosestAgentTeam(Team, In:GetGoalLocation())
		if ClosestAgent:Getnth()==pAgent:Getnth() then
			return MAX_Prob
		end
	end
	return 0
end

function ForwardAI:DefenceP5(pAgent)
	MarkAgent = GetAgentToMark(pAgent) 
--[[
	aLoc = In:GetLocation(pAgent)
	mLoc = In:GetLocation(MarkAgent)
	diffVect = aLoc-mLoc
	len = diffVect:Length()
]]--
	len = In:GetDistance(pAgent, MarkAgent)
	
	return DistMaxMark(self.pos)/(len+1)
end

function ForwardAI:DefenceP6(pAgent)
	if In:CheckSkill(pAgent,SKILL_SHOOTMARK)==true then
		state = In:GetState(pAgent)
		MarkAgent = GetAgentToMark(pAgent) 
		if In:IsAttachBall(MarkAgent) and In:GetDistance(pAgent, MarkAgent)<DIST_Disturb and state~=STATE_MOVE then
			return In:GetShootProb(MarkAgent)/Pos_Prob_MinCanShoot(self.pos)*self:DefenceP5(pAgent)
		end
	end
	return 0
end

function ForwardAI:DefenceP7(pAgent)
	return MarkRebound(pAgent)
end


------------------------------------------------------
---- 각 Action의 확률값 계산

function ForwardAI:AttackShoot(pAgent)
	local Prob={}
--	Prob[1] = math.min(self:AttackP7(pAgent)*1.0,MAX_Prob)
	Prob[1] = math.min(self:AttackP14(pAgent)*1.0,MAX_Prob)
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:AttackPass(pAgent)
	local Prob={}
	Prob[1] = math.min(self:AttackP2(pAgent)*0.05,MAX_Prob)
	Prob[2] = math.min(self:AttackP11(pAgent)*0.5,MAX_Prob) 
	Prob[3] = math.min(self:AttackP8(pAgent)*0.05,MAX_Prob)
	Prob[4] = math.min(self:AttackP9(pAgent)*0.01,MAX_Prob)
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:AttackMoveToShootArea(pAgent)
	local Prob={}
	Prob[1] = math.min(self:AttackP3(pAgent)*7,MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:AttackBreakThrough(pAgent)
	local Prob={}
	Prob[1] = math.min(self:AttackP4(pAgent)*10,MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end


function ForwardAI:AttackMoveRebound(pAgent)
	local Prob={}
	Prob[1] = math.min(self:AttackP10(pAgent),MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:AttackMoveTo3Point(pAgent)
	local Prob={}
	Prob[1] = math.min(self:AttackP12(pAgent)*2.0,MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:AttackFake(pAgent)
	local Prob={}
--	Prob[1] = math.min(self:AttackP13(pAgent)*2,MAX_Prob) 
	Prob[1] = math.min(self:AttackP3(pAgent)*0.01,MAX_Prob) 
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:AttackStandToShoot(pAgent)
	local Prob={}
	Prob[1] = math.min(self:AttackP1(pAgent)*3.0,MAX_Prob) 
	Prob[2] = math.min(self:AttackP6(pAgent)*1.0,MAX_Prob) 
	Prob[3] = math.min(self:AttackP17(pAgent)*0.3,MAX_Prob) -- bhcho 070629
	Prob[4] = math.min(self:AttackP18(pAgent)*1.0,MAX_Prob)
	Prob[5] = math.min(self:AttackP7(pAgent)*1.0,MAX_Prob)
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:AttackBackDown(pAgent)
	local Prob={}
	Prob[1] = math.min(self:AttackP15(pAgent)*0.5,MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:AttackDoubleClutch(pAgent)
	local Prob={}
	Prob[1] = math.min(self:AttackP16(pAgent)*0.5,MAX_Prob)
	max, index = FindMax(Prob)
	return max
end


function ForwardAI:OffenceMoveO(pAgent)
	local Prob={}
	Prob[1] = math.min(self:OffenceP1(pAgent),MAX_Prob) 
	Prob[2] = math.min(self:OffenceP2(pAgent),MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:OffenceCallPass(pAgent)
	local Prob={}
	Prob[1] = math.min(self:OffenceP3(pAgent)*0.5,MAX_Prob)  -- 값 확인
	max, index = FindMax(Prob)

	return max
end

function ForwardAI:OffenceMoveTo3Point(pAgent)
	local Prob={}
	Prob[1] = math.min(self:OffenceP4(pAgent),MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:OffenceRebound(pAgent)
	local Prob={}
	Prob[1] = math.min(self:OffenceP5(pAgent)*1.0,MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end


function ForwardAI:DefenceStealIn(pAgent)
	local Prob={}
	Prob[1] = math.min(self:DefenceP1(pAgent)*0.2,MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:DefenceBlock(pAgent)
	local Prob={}
	Prob[1] = math.min(self:DefenceP2(pAgent)*4.,MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end


function ForwardAI:DefenceMoveMark(pAgent)
	local Prob={}
	Prob[1] = math.min(self:DefenceP3(pAgent)*2.,MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:DefenceMoveRebound(pAgent)
	local Prob={}
	Prob[1] = math.min(self:DefenceP4(pAgent)*0.0,MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:DefenceFaceUp(pAgent)
	local Prob={}
	Prob[1] = math.min(self:DefenceP5(pAgent)*0.,MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:DefenceDisturb(pAgent)
	local Prob={}
	Prob[1] = math.min(self:DefenceP6(pAgent)*3.,MAX_Prob)
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:DefenceRebound(pAgent)
	local Prob={}
	Prob[1] = math.min(self:DefenceP7(pAgent)*1.0,MAX_Prob)
	max, index = FindMax(Prob)
	return max
end


function ForwardAI:CommonCatch(pAgent)
	local Prob={}
	Prob[1] = math.min(self:CommonP1(pAgent),MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:CommonRebound(pAgent)
	local Prob={}
	Prob[1] = math.min(self:CommonP2(pAgent)*8,MAX_Prob) 
	Prob[2] = math.min(self:CommonP4(pAgent),MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end

function ForwardAI:CommonMoveRebound(pAgent)
	local Prob={}
	Prob[1] = math.min(self:CommonP3(pAgent),MAX_Prob) 
	
	max, index = FindMax(Prob)
	return max
end

---- Decision

function ForwardAI:Decision(pAgent, mode, ProbArr) 
	pAgent:SetPrevDecision(mode)
	len = table.getn(ProbArr)

	ret = RandomDecision(ProbArr)
	if mode==AttackDecision then
		if ret==1 then
--			if In:CheckSkill(pAgent, SKILL_DBCLUTCH)==false then
				ShootAction(pAgent)
				Out:SendAgentState(pAgent, "Shoot")
--			else
--				DoubleClutchAction(pAgent)
--				Out:SendAgentState(pAgent, "DoubleClutch")
--			end
		elseif ret==2 then
			PassAction(pAgent)
			Out:SendAgentState(pAgent, "Pass")
		elseif ret==3 then
			MoveToShootAreaAction(pAgent)
			Out:SendAgentState(pAgent, "MoveToShootArea")
		elseif ret==4 then
			BreakThroughAction(pAgent)
			Out:SendAgentState(pAgent, "BreakThrough")
		elseif ret==5 then
			MoveReboundAction(pAgent)
			Out:SendAgentState(pAgent, "MoveRebound")
		elseif ret==6 then
			MoveTo3PointAction(pAgent)
			Out:SendAgentState(pAgent, "MoveTo3Point")
		elseif ret==7 then
			FakeAction(pAgent)
			Out:SendAgentState(pAgent, "Fake")
		elseif ret==8 then
			StandToShootAction(pAgent)
			Out:SendAgentState(pAgent, "StandToShoot")
		elseif ret==9 then
			BackDownAction(pAgent)
			Out:SendAgentState(pAgent, "BackDown")
		elseif ret==10 then
			DoubleClutchAction(pAgent)
			Out:SendAgentState(pAgent, "DoubleClutch")
		else
		end
	elseif mode==CommonDecision then
		if ret==1 then
			CatchAction(pAgent)
			Out:SendAgentState(pAgent, "Catch")
		elseif ret==2 then
			ReboundAction(pAgent)
			Out:SendAgentState(pAgent, "Rebound")
		elseif ret==3 then
			MoveReboundAction(pAgent)
			Out:SendAgentState(pAgent, "MoveRebound")
		else
		end
	elseif mode==OffenceDecision then
		if ret==1 then
			MoveOAction(pAgent)
			Out:SendAgentState(pAgent, "MoveO")
		elseif ret==2 then
			CallPassAction(pAgent)
			Out:SendAgentState(pAgent, "CallPass")
		elseif ret==3 then
			MoveTo3PointAction(pAgent)
			Out:SendAgentState(pAgent, "MoveTo3Point")
		elseif ret==4 then
			ReboundAction(pAgent)
			Out:SendAgentState(pAgent, "Rebound")
		end
	else
		if ret==1 then
			StealInAction(pAgent)
			Out:SendAgentState(pAgent, "StealIn")
		elseif ret==2 then
			BlockAction(pAgent)
			Out:SendAgentState(pAgent, "Block")
		elseif ret==3 then
			MoveMarkAction(pAgent)
			Out:SendAgentState(pAgent, "MoveMark")
		elseif ret==4 then
			MoveReboundAction(pAgent)
			Out:SendAgentState(pAgent, "MoveRebound")
		elseif ret==5 then
			FaceUpAction(pAgent)
			Out:SendAgentState(pAgent, "FaceUp")
		elseif ret==6 then
			DisturbAction(pAgent)
			Out:SendAgentState(pAgent, "Disturb")
		elseif ret==7 then
			ReboundAction(pAgent)
			Out:SendAgentState(pAgent, "Rebound")
		else
		end
	end
end

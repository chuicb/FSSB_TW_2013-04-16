-- INCLUDE
-- 에이전트 프로파일 포함
--dofile("dreamAI/Script/system_profile.lua")	
-- 기본 AI 숫지
--dofile("dreamAI/Script/system_const.lua")	
-- 기본 AI 함수
--dofile("dreamAI/Script/system_functions.lua")	

--dofile("dreamAI/Script/Position/CenterAI.lua")	-- bhcho 070619
--dofile("dreamAI/Script/Position/ForwardAI.lua")	-- bhcho 070619
--dofile("dreamAI/Script/Position/GuardAI.lua")	-- bhcho 070619
--dofile("dreamAI/Script/Position/ProfileFunc.lua")	-- bhcho 070620
--dofile("dreamAI/Script/Position/CenterProfile.lua")	-- bhcho 070620
--dofile("dreamAI/Script/Position/ForwardProfile.lua")	-- bhcho 070620
--dofile("dreamAI/Script/Position/GuardProfile.lua")	-- bhcho 070620
--dofile("dreamAI/Script/Position/CenterAgentProfile.lua")	-- bhcho 070620
--dofile("dreamAI/Script/Position/ForwardAgentProfile.lua")	-- bhcho 070620
--dofile("dreamAI/Script/Position/GuardAgentProfile.lua")	-- bhcho 070620

In = {}
Out = {}
Adaptor = {}

AttackDecision = 1
CommonDecision = 2
OffenceDecision = 3
DefenceDecision = 4

-- bhcho 070612 start
DEFAULT = 0
MOVETOSHOOTAREA = 1
STANDTOSHOOT = 2
PASS = 3
SHOOT = 4
MOVEREBOUND = 5
BREAKTHROUGH = 6
CATCH = 7
REBOUND = 8
MOVEO = 9
CALLPASS = 10
STEALIN = 11
FACEUP = 12
BLOCK = 13
DISTURB = 14
MOVEMARK = 15
MOVETO3POINT = 16
FAKE = 17
--STANDTOSHOOT = 18
BACKDOWN = 19
HOOKSHOOT = 20
DOUBLECLUTCH = 21
-- bhcho 070612 end
CountDirKey = {}

function Start(pAgent)
	mode = GetMode()
	bTeam = In:GetTeam(pAgent)
	CountDirKey[bTeam*mode + pAgent:Getnth()] = 0
	
	if StartP6(pAgent)==true or StartP7(pAgent)==true or StartP8(pAgent)==true or StartP9(pAgent)==true or StartP10(pAgent)==true or StartP11(pAgent)==true then
		return
	end
	
	if MarkRebound(pAgent)>0 then
		ReboundAction(pAgent)
		return
	end
		
	if StartP1(pAgent)==true then
		Attack(pAgent)
	else
		if (StartP2(pAgent)==true and StartP3(pAgent)==true) or StartP5(pAgent)==true then
			Common(pAgent)
		elseif StartP4(pAgent)==true then
			Defence(pAgent)
		else
			Offence(pAgent)
		end
	end
end

-----------------------------------------------------
---- Start 관련 패턴
function StartP1(pAgent)
	ret = In:IsAttachBall(pAgent)
	return ret
end

function StartP2(pAgent)
--	if In:GetAttachBallPlayer()~=nil then -- bhcho 070621
	if IsLoseBall()==false then
		return false
	end
	return true
end

function StartP3(pAgent)
	Team = In:GetTeam(pAgent)
	BallLoc = In:GetBallLocation()
	pClosestAgent = In:GetClosestAgentTeam(Team, BallLoc)
	
	if pClosestAgent~=nil and pClosestAgent:Getnth()==pAgent:Getnth() then
		return true
	end
	return false
end

function StartP4(pAgent)
	ret = In:IsDefence(pAgent)
	return ret
end

function StartP5(pAgent) -- bhcho 070615
--[[	state = In:GetBallState()
	Team = In:GetTeam(pAgent)
	
	pClosestAgent = In:GetClosestAgentTeam(Team, In:GetGoalLocation())

	if (state==BALLSTATE_SHOOT or state==BALLSTATE_LOSE) and pClosestAgent~=nil and pClosestAgent:Getnth()==pAgent:Getnth() then -- bhcho 070626
		return true
	end
	return false
	]]--
	if IsNoGoal>=1 then
		fLoc = In:GetFinalPosition()
		dest = (fLoc + In:GetGoalLocation())/2
		
		pClosestAgent = In:GetClosestAgentTeam(Team, dest)
		if pClosestAgent~=nil and pClosestAgent:Getnth()==pAgent:Getnth() then
		return true
		end	
	end
	return false
end

function StartP6(pAgent)
	if pAgent:GetPrevAction()==FACEUP then 
		if pAgent:GetPrevFrame()+TIME_FaceUp >= FrameCount then
			return true
		else
			Out:SendKeycode(pAgent, GF_KEYCODE_W, false)
		end
	end
	return false
end

function StartP7(pAgent)
	if pAgent:GetPrevAction()==DISTURB and pAgent:GetPrevFrame()+TIME_Disturb >= FrameCount then
		return true
	end
	return false
end

function StartP8(pAgent)
	if pAgent:GetPrevAction()==FAKE and pAgent:GetPrevFrame()+TIME_Fake >= FrameCount then
		return true
	end
	return false
end

function StartP9(pAgent)
	if pAgent:GetPrevAction()==BACKDOWN then
		if pAgent:GetPrevFrame()+TIME_BackDown >= FrameCount then
			return true
		else
			Out:SendKeycode(pAgent, GF_KEYCODE_W, false)
		end
	end
	return false
end

function StartP10(pAgent)
	pAction = pAgent:GetPrevAction()
	state = In:GetState(pAgent) 
	if pAction==SHOOT then
		if state>=STATE_SHOOT and state<=STATE_GOSHOOT then
			return true
		end
	end
	if pAction==REBOUND then
		if state==STATE_REBOUND  then
			return true
		end
	end
	if pAction==BLOCK then
		if state==STATE_BLOCK or state==STATE_BLOCKOUT  then
			return true
		end
	end
	if pAction==PASS then
		if (state==STATE_PASSOUT or state==STATE_PASSOUT2 or In:IsAttachBall(pAgent)==true) and pAgent:GetPrevFrame()+TIME_NoOutput >= FrameCount then
			return true
		end
	end
--	if (pAction==PASS or pAction==SHOOT or pAction==REBOUND or pAction==BLOCK) and pAgent:GetPrevFrame()+TIME_NoOutput >= FrameCount then
--		return true
--	end
	return false
end

function StartP11(pAgent)
	pAction = pAgent:GetPrevAction()
	if pAction==STANDTOSHOOT and pAgent:GetPrevFrame()+TIME_StandToShoot >= FrameCount then
--		stop(pAgent)
		return true
	end
	return false
end



function Attack(pAgent)
	pos = PositionGroup(In:GetEffPosition(pAgent))
	if pos==CENTER then
		pCenterAI:Attack(pAgent)
	elseif pos==FORWARD then
		pForwardAI:Attack(pAgent)
	else
		pGuardAI:Attack(pAgent)
	end
end

function Common(pAgent)
	pos = PositionGroup(In:GetEffPosition(pAgent))
	if pos==CENTER then
		pCenterAI:Common(pAgent)
	elseif pos==FORWARD then
		pForwardAI:Common(pAgent)
	else
		pGuardAI:Common(pAgent)
	end
end

function Offence(pAgent)
	pos = PositionGroup(In:GetEffPosition(pAgent))
	if pos==CENTER then
		pCenterAI:Offence(pAgent)
	elseif pos==FORWARD then
		pForwardAI:Offence(pAgent)
	else
		pGuardAI:Offence(pAgent)
	end
end

function Defence(pAgent)
	pos = PositionGroup(In:GetEffPosition(pAgent))
	if pos==CENTER then
		pCenterAI:Defence(pAgent)
	elseif pos==FORWARD then
		pForwardAI:Defence(pAgent)
	else
		pGuardAI:Defence(pAgent)
	end
end

--[[
------------------------------------------------------
---- Decision

function Decision(pAgent, mode, ProbArr) -- Decision도 포지션별로 분리해야할 듯...
	pAgent:SetPrevDecision(mode)
	len = table.getn(ProbArr)

	ret = RandomDecision(ProbArr)
	if mode==AttackDecision then
		if ret==1 then
			ShootAction(pAgent)
			Out:SendAgentState(pAgent, "Shoot")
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
			pos = PositionGroup(In:GetEffPosition(pAgent))
			if pos == CENTER then
				HookShootAction(pAgent)
				Out:SendAgentState(pAgent, "HookShoot")
			elseif pos == FORWARD then
				DoubleClutchAction(pAgent)
				Out:SendAgentState(pAgent, "DoubleClutch")
			end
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
		else
		end
	end
end
]]--
------------------------------------------------------
---- Action
function DefaultAction(pAgent)
	pAgent:SetPrevAction(DEFAULT, FrameCount)
	stop(pAgent)
end

function ShootAction(pAgent)
	
	if In:GetBallState()~=BALLSTATE_USER or pAgent:GetPrevAction()==SHOOT then
		return
	end

	pAgent:SetPrevAction(SHOOT, FrameCount)
	Loc = In:GetLocation(pAgent)

	if In:IsAttachBall(pAgent)==true and (In:GetState(pAgent)<STATE_SHOOT or In:GetState(pAgent)>STATE_GOSHOOT) then

-- 근거리일 경우
		if GetGoalDistance(pAgent) <= DIST_LayUp then
--[[
			Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false)
			pAgent:SetOldDirKeyCode( GF_KEYCODE_NONE)
			if Loc:GetX() > Dist_RimToShoot() then			--X_NearRim 
				Out:SendKeycode(pAgent, GF_KEYCODE_UP, true) -- 정면 슛 쏘게
				pAgent:SetOldDirKeyCode( GF_KEYCODE_UP) 
			else
				if Loc:GetZ() < 0. then -- bhcho 070510 : 에러 수정
					Out:SendKeycode(pAgent, GF_KEYCODE_LEFT, true) -- 정면 슛 쏘게
					pAgent:SetOldDirKeyCode( GF_KEYCODE_LEFT) 
				else
					Out:SendKeycode(pAgent, GF_KEYCODE_RIGHT, true) -- 정면 슛 쏘게
					pAgent:SetOldDirKeyCode( GF_KEYCODE_RIGHT)
				end
			end
]]--
		GenDirKey(pAgent, In:GetGoalLocation()-In:GetLocation(pAgent))
		end
--
		stop(pAgent) -- bhcho 0704
		Out:SendKeycode(pAgent, GF_KEYCODE_D, true)
		Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)
--		Out:DebugStr("Shoot")
	end
end

function PassAction(pAgent)
	if In:IsAttachBall(pAgent)==true then
		pAgent:SetPrevAction(PASS, FrameCount)
		Out:SendKeycode(pAgent, GF_KEYCODE_S, true)
--		Out:DebugStr("Pass")
	end
end

function MoveToShootAreaAction(pAgent)
	pAgent:SetPrevAction(MOVETOSHOOTAREA, FrameCount)
	
	NextDir = In:GetNextDirection(pAgent)
--	EvadeMove(pAgent, NextDir) -- 수정 필요
	NextDir = NextDir-In:GetLocation(pAgent)
	GenDirKey(pAgent, NextDir)

end

function BreakThroughAction(pAgent)
	pAgent:SetPrevAction(BREAKTHROUGH, FrameCount)
	Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false)
	pAgent:SetOldDirKeyCode( GF_KEYCODE_NONE)

	if math.random()<0.5 then
		Out:SendKeycode(pAgent, GF_KEYCODE_LEFT, true)
		pAgent:SetOldDirKeyCode( GF_KEYCODE_LEFT)
	else
		Out:SendKeycode(pAgent, GF_KEYCODE_RIGHT, true)
		pAgent:SetOldDirKeyCode( GF_KEYCODE_RIGHT)
	end
	
	mode = GetMode()
	bTeam = In:GetTeam(pAgent)
	nth = pAgent:Getnth()	
	CountDirKey[bTeam*mode + nth] = CountDirKey[bTeam*mode + nth] + 1
	if CountDirKey[bTeam*mode + nth] >= 2 then
		s = string.format("%d %d",pAgent:GetPrevAction(), CountDirKey[bTeam*mode + nth])
		Out:DebugStr(s)
	end

	Out:SendKeycode(pAgent, GF_KEYCODE_A, true)
--	Out:DebugStr("BreakThrough")
end

function FakeAction(pAgent)
--	if In:GetState(pAgent)>=STATE_SHOOT and In:GetState(pAgent)<=STATE_GOSHOOT then
--		return
--	end
	pAgent:SetPrevAction(FAKE, FrameCount)
	stop(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_D_, true) -- 어떤 때는 슈팅 실행 false 언제 눌러 줄까?
--	Out:DebugStr("Fake")
end

function StandToShootAction(pAgent)
	pAgent:SetPrevAction(STANDTOSHOOT, FrameCount)
	
-- 원거리일 경우
		if GetGoalDistance(pAgent) > DIST_LayUp then
--[[
			Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false)
			pAgent:SetOldDirKeyCode( GF_KEYCODE_NONE)
			Loc = In:GetLocation(pAgent)
			if Loc:GetX() > Dist_RimToShoot() then			--X_NearRim 
				Out:SendKeycode(pAgent, GF_KEYCODE_UP, true) -- 정면 슛 쏘게
				pAgent:SetOldDirKeyCode( GF_KEYCODE_UP) 
			else
				if Loc:GetZ() < 0. then -- bhcho 070510 : 에러 수정
					Out:SendKeycode(pAgent, GF_KEYCODE_LEFT, true) -- 정면 슛 쏘게
					pAgent:SetOldDirKeyCode( GF_KEYCODE_LEFT) 
				else
					Out:SendKeycode(pAgent, GF_KEYCODE_RIGHT, true) -- 정면 슛 쏘게
					pAgent:SetOldDirKeyCode( GF_KEYCODE_RIGHT)
				end
			end
	]]--
			GenDirKey(pAgent, In:GetGoalLocation()-In:GetLocation(pAgent))
		end
--	
--	stop(pAgent)
end

function BackDownAction(pAgent)
	pAgent:SetPrevAction(BACKDOWN, FrameCount)
	Out:SendKeycode(pAgent, GF_KEYCODE_W, true)
--	gLoc = In:GetGoalLocation()
	gLoc = SVector(12,0,0) -- bhcho 070625
	aLoc = In:GetLocation(pAgent)
	NextDir = gLoc - aLoc
	GenDirKeyNoEvade(pAgent, NextDir)
--	GenDirKey(pAgent, NextDir)
end

function HookShootAction(pAgent)
	if In:GetBallState()~=BALLSTATE_USER or pAgent:GetPrevAction()==HOOKSHOOT then
		return
	end

	pAgent:SetPrevAction(HOOKSHOOT, FrameCount)

	Loc = In:GetLocation(pAgent)

	if In:IsAttachBall(pAgent)==true and (In:GetState(pAgent)<STATE_SHOOT or In:GetState(pAgent)>STATE_GOSHOOT) then
		Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false)
		pAgent:SetOldDirKeyCode( GF_KEYCODE_NONE)
		if Loc:GetX() > Dist_RimToShoot() then			--X_NearRim 
			Out:SendKeycode(pAgent, GF_KEYCODE_DOWN, true) -- 정면 슛 쏘게
			pAgent:SetOldDirKeyCode( GF_KEYCODE_DOWN) 
		else
			if Loc:GetZ() < 0. then -- bhcho 070510 : 에러 수정
				Out:SendKeycode(pAgent, GF_KEYCODE_RIGHT, true) -- 정면 슛 쏘게
				pAgent:SetOldDirKeyCode( GF_KEYCODE_RIGHT) 
			else
				Out:SendKeycode(pAgent, GF_KEYCODE_LEFT, true) -- 정면 슛 쏘게
				pAgent:SetOldDirKeyCode( GF_KEYCODE_LEFT)
			end
		end

		mode = GetMode()
		bTeam = In:GetTeam(pAgent)
		nth = pAgent:Getnth()	
		CountDirKey[bTeam*mode + nth] = CountDirKey[bTeam*mode + nth] + 1
		if CountDirKey[bTeam*mode + nth] >= 2 then
			s = string.format("%d %d",pAgent:GetPrevAction(), CountDirKey[bTeam*mode + nth])
			Out:DebugStr(s)
		end

		Out:SendKeycode(pAgent, GF_KEYCODE_D, true)
		Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)
--		Out:DebugStr("HookShoot")
	end
end

function DoubleClutchAction(pAgent)
	if In:GetBallState()~=BALLSTATE_USER or pAgent:GetPrevAction()==DOUBLECLUTCH then
		return
	end

	pAgent:SetPrevAction(DOUBLECLUTCH, FrameCount)

	Loc = In:GetLocation(pAgent)

	if In:IsAttachBall(pAgent)==true and (In:GetState(pAgent)<STATE_SHOOT or In:GetState(pAgent)>STATE_GOSHOOT) then
		Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false)
		pAgent:SetOldDirKeyCode( GF_KEYCODE_NONE)
		if Loc:GetX() > Dist_RimToShoot() then			--X_NearRim 
			Out:SendKeycode(pAgent, GF_KEYCODE_UP, true) -- 정면 슛 쏘게
			pAgent:SetOldDirKeyCode( GF_KEYCODE_UP) 
		else
			if Loc:GetZ() < 0. then -- bhcho 070510 : 에러 수정
				Out:SendKeycode(pAgent, GF_KEYCODE_LEFT, true) -- 정면 슛 쏘게
				pAgent:SetOldDirKeyCode( GF_KEYCODE_LEFT) 
			else
				Out:SendKeycode(pAgent, GF_KEYCODE_RIGHT, true) -- 정면 슛 쏘게
				pAgent:SetOldDirKeyCode( GF_KEYCODE_RIGHT)
			end
		end

		mode = GetMode()
		bTeam = In:GetTeam(pAgent)
		nth = pAgent:Getnth()	
		CountDirKey[bTeam*mode + nth] = CountDirKey[bTeam*mode + nth] + 1
		if CountDirKey[bTeam*mode + nth] >= 2 then
			s = string.format("%d %d",pAgent:GetPrevAction(), CountDirKey[bTeam*mode + nth])
			Out:DebugStr(s)
		end

		Out:SendKeycode(pAgent, GF_KEYCODE_D_D, true) -- 안되네~~
--		Out:DebugStr("DoubleClutch")
	end
end


function MoveOAction(pAgent)
	pAgent:SetPrevAction(MOVEO, FrameCount)
	NextDir = In:GetNextDirection(pAgent)
--	EvadeMove(pAgent, NextDir) -- 수정 필요
	NextDir = NextDir-In:GetLocation(pAgent)


	if In:GetBallState()==BALLSTATE_PASS and (OldTurnFrameCount+TIME_Turn)<=FrameCount then
		NextDir = In:GetGoalLocation()-In:GetLocation(pAgent)
		r = math.random()
		if r<0.5 then
			NextDir = NextDir:RotateAboutGlobalY(-PI/2.0)
		else
			NextDir = NextDir:RotateAboutGlobalY(PI/2.0)
		end
		GenDirKey(pAgent, NextDir)
		OldTurnFrameCount = FrameCount
		return
	end

	if NextDir:Length()>0.3 then -- 임시
		GenDirKey(pAgent, NextDir)
	else
		stop(pAgent)
	end
end

function CallPassAction(pAgent)
	pAgent:SetPrevAction(CALLPASS, FrameCount)
	if In:GetBallState()==BALLSTATE_USER then
--		Out:SendKeycode(pAgent, GF_KEYCODE_S, true) -- CallPass와 다이빙캐치 구분 방법
--		Out:SendKeycode(pAgent, GF_KEYCODE_S, false) -- 
	end
end

function MoveTo3PointAction(pAgent)
	pAgent:SetPrevAction(MOVETO3POINT, FrameCount)
	aLoc = In:GetLocation(pAgent)
--	NextDir = aLoc-SVector(12,0,0)
--	gLoc = In:GetGoalLocation()
	gLoc = SVector(12,0,0)
	NextDir = aLoc-gLoc
	bTeam = In:GetTeam(pAgent)
	mode = GetMode()
	if NextDir:Length()<DIST_3Point then
		GenDirKey(pAgent, NextDir)
	else
		-- 좀 더 테스트
		BallClearMoveLoc = aLoc
		if BallClearMoveFrame[bTeam*mode + pAgent:Getnth()]+15<=FrameCount then
			BallClearMoveFrame[bTeam*mode + pAgent:Getnth()] = FrameCount
--[[
			BallClearMoveLoc:SetX(gLoc:GetX()-BallClearMoveLoc:GetX())
			if math.random()<0.5 then
				BallClearMoveLoc = BallClearMoveLoc:RotateAboutGlobalY(5*PI/180.)
			else
				BallClearMoveLoc = BallClearMoveLoc:RotateAboutGlobalY(-5*PI/180.)
			end
			BallClearMoveLoc:SetX(gLoc:GetX()-BallClearMoveLoc:GetX())
]]--
			if math.random()<0.5 then
				NextDir = NextDir:RotateAboutGlobalY(PI/2.)
			else
				NextDir = NextDir:RotateAboutGlobalY(-PI/2.)
			end
			GenDirKeyNoEvade(pAgent, NextDir)
		end
--		NextDir = BallClearMoveLoc - aLoc
--		if BallClearMoveLoc:GetX()>=11.0 then
--			NextDir = SVector(-1,0,0)
--		end
--		GenDirKeyNoEvade(pAgent, NextDir)
	end
end

function StealInAction(pAgent)
	pAgent:SetPrevAction(STEALIN, FrameCount)
	MarkAgent = GetAgentToMark(pAgent) 
	dist = In:GetDistance(pAgent, MarkAgent)
	if In:IsAttachBall(MarkAgent)==true and dist<DistMaxSteal(In:GetEffPosition(pAgent)) and dist>=DistMinSteal(In:GetEffPosition(pAgent)) then
		Out:SendKeycode(pAgent, GF_KEYCODE_S, true)
--		Out:DebugStr("Steal")
	end
end

function BlockAction(pAgent)
	pAgent:SetPrevAction(BLOCK, FrameCount)
	Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)
--	Out:DebugStr("Block")
end


function MoveMarkAction(pAgent)
	pAgent:SetPrevAction(MOVEMARK, FrameCount)
	aLoc = In:GetLocation(pAgent) 


	NextDir = GetDefencePoint(pAgent)
	if NextDir~=nil then  -- bhcho 070612
		NextDir = NextDir - aLoc
	
		
		if NextDir:Length()>DistMinMove(In:GetEffPosition(pAgent)) then -- 임시
			GenDirKey(pAgent, NextDir)
		else
			stop(pAgent)
		end

		MarkAgent = GetAgentToMark(pAgent) 
		dist = In:GetDistance(pAgent, MarkAgent)
		if In:IsAttachBall(MarkAgent)==true and dist<DistMaxFaceUp(In:GetEffPosition(pAgent)) and dist>=DistMinFaceUp(In:GetEffPosition(pAgent)) and GetGoalDistance(pAgent)<GetGoalDistance(MarkAgent) then
			if pAgent:GetbIsWPressed()==false then
				Out:SendKeycode(pAgent, GF_KEYCODE_W, true)	
				pAgent:SetbIsWPressed(true)
			end
		else
			if pAgent:GetbIsWPressed()==true then
				Out:SendKeycode(pAgent, GF_KEYCODE_W, false)	
				pAgent:SetbIsWPressed(false)
			end
		end
	end

end

function CatchAction(pAgent)
	pAgent:SetPrevAction(CATCH, FrameCount)
	bLoc = In:GetBallLocation()

	NextDir = bLoc - In:GetLocation(pAgent)
	GenDirKey(pAgent, NextDir)

	if In:CheckSkill(pAgent,SKILL_DIVECATCH)==true and In:GetBallState()==BALLSTATE_LOSE and NextDir:Length()>DIST_DivingMin and  NextDir:Length()<DIST_DivingMax and bLoc:GetY()<=Y_DivingMax and bLoc:GetY()>=Y_DivingMin then -- bhcho 070626
		Out:SendKeycode(pAgent, GF_KEYCODE_S, true)
		s = string.format("%f %f", NextDir:Length(), bLoc:GetY())
--		Out:DebugStr(s)
--		Out:DebugStr("Diving")
		return
	end
	
end

function ReboundAction(pAgent)
	pAgent:SetPrevAction(REBOUND, FrameCount)
--[[
	state = In:GetState(pAgent)
	if In:GetAttachBallPlayer() ~= nil and state==STATE_REBOUND then
		if PositionGroup(In:GetEffPosition(pAgent))==CENTER and In:CheckSkill(pAgent,SKILL_TIPIN)==true then
				Out:SendKeycode(pAgent, GF_KEYCODE_D_D, true)
--				Out:DebugStr("TipIn")
		end
		return
	end
]]--
	bLoc = In:GetBallLocation()
	aLoc = In:GetLocation(pAgent)
	Dir = bLoc - aLoc
	GenDirKey(pAgent, Dir)
	
	if In:CheckSkill(pAgent,SKILL_TIPIN)==true and In:GetPlayerMode(pAgent)==2 and math.random()<PROB_TipIn then
		Out:SendKeycode(pAgent, GF_KEYCODE_D_D, true)
--		Out:DebugStr("TipIn")
	else
		Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)
--		Out:DebugStr("Rebound")
	end
end

function MoveReboundAction(pAgent)
	pAgent:SetPrevAction(MOVEREBOUND, FrameCount)
--	NextDir = In:GetBallLocation()-In:GetLocation(pAgent)
--	NextDir = In:GetGoalLocation()-In:GetLocation(pAgent) -- bhcho 070626
	dest = (In:GetFinalPosition()+In:GetGoalLocation())/2
	NextDir = dest-In:GetLocation(pAgent) -- bhcho 070626
	if NextDir:Length()>DistMinMove(In:GetEffPosition(pAgent)) then
		GenDirKey(pAgent, NextDir)
	else
		if PositionGroup(In:GetEffPosition(pAgent))==CENTER then
--			Out:SendKeycode(pAgent, GF_KEYCODE_W, true)
--			Out:SendKeycode(pAgent, GF_KEYCODE_W, false)
			stop(pAgent)
		else
			stop(pAgent)
		end
	end
end

function FaceUpAction(pAgent)
	stop(pAgent)
	pAgent:SetPrevAction(FACEUP, FrameCount)
	Out:SendKeycode(pAgent, GF_KEYCODE_W, true)
--	Out:DebugStr("FaceUp")
end

function DisturbAction(pAgent)
	pAgent:SetPrevAction(DISTURB, FrameCount)
	stop(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_A, true)
--	Out:DebugStr("Disturb")
end


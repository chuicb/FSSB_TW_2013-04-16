---------------
-- INCLUDE
---------------

-- 미니게임 공통헤더 포함
--dofile("dreamAI/Script/minigame/Common_Func.lua")
-- 블럭모드 액션파일 포함
--dofile("dreamAI/Script/minigame/Minigame_Action.lua")

AI_CHARACTER_NUM = 0

-- 초기 캐릭터 위치
-- char4 = 3.0f -1.0f
-- char5 = 8.0f -0.5f
StayPointShooter = 
{
	Vec = SVector(3.0, 0.0, -1.0)
}
StayPointPasser =
{
	Vec = SVector(8.0, 0.0, -0.5)
}

StayPoints = 
{
	{ Vec = SVector(5.0, 0.0, 4.5)	},
	{ Vec = SVector(4.0, 0.0, 0.0)	},
	{ Vec = SVector(5.0, 0.0, -4.5)	},
	
	{ Vec = SVector(10.0, 0.0, 2.0)	},
	{ Vec = SVector(9.0, 0.0, 0.0)	},
	{ Vec = SVector(10.0, 0.0, -2.0)},
	
	{ Vec = SVector(9.0, 0.0, 3.5)	},
	{ Vec = SVector(8.0, 0.0, 0.0)	},
	{ Vec = SVector(9.0, 0.0, -3.5)	},
}

-----------------
-- DECISION
----------------

-- 시나리오 생성
tb_ScenarioShooter = {-- stage
				"Pass_4to5",
				"Move_4",
				"Shoot_4",
				--result
				"Move_Init",
				"End",
				}
tb_ScenarioShooter_2 = {-- stage
				"Pass_4to5",
				"Move_4",
				"Shoot_4",
				--"FackMove_4",
				"Shoot_4",
				--result
				"Move_Init",
				"End",
				}
tb_ScenarioPasser = {--stage
			--	"Pass_5to4",
				"Catch_5",
				--resule
				"Pass_return",
				"Move_Init",
				"End",
				}

nTryShootNum = 0;

function GetAgentToMark(pAgent)
	return In:GetAgentByID(1)
end

function GetAIPlayer(pAgent)
	return nil
end 

function AIPeriod(pos)
	return 2
end

function InitStepNum()
	AI_CHARACTER_NUM = AI_CHARACTER_NUM+1
	
	if(In:GetTutoStep() == 1) then	-- 첫번째 스테이지
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 설명 시작
		nExplainStepLen	= 1	-- 2개의 다이어로그가 있다
				
		AI_4.tb_Scenario = tb_ScenarioShooter;
		AI_4.bIsShooter = true;
		AI_Shooter = AI_4;
		AI_5.tb_Scenario = tb_ScenarioPasser;
		AI_5.bIsShooter = false;
		AI_Passer = AI_5;
		
		CurrentPoint = 1
		bShootFake = false
	elseif(In:GetTutoStep() == 6) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		
		AI_6.tb_Scenario = tb_ScenarioShooter;
		AI_6.bIsShooter = true;
		AI_Shooter = AI_6;
		AI_5.tb_Scenario = tb_ScenarioPasser;
		AI_5.bIsShooter = false;
		AI_Passer = AI_5;
		
		CurrentPoint = 4		
		StayPointShooter.Vec = SVector(8.0, 0.0, 0.0)
		StayPointPasser.Vec = SVector(7.0, 0.0, 3.5)
	elseif(In:GetTutoStep() == 11) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		
		AI_5.tb_Scenario = tb_ScenarioShooter;
		AI_5.bIsShooter = true;
		AI_Shooter = AI_5;
		AI_4.tb_Scenario = tb_ScenarioPasser;
		AI_4.bIsShooter = false;
		AI_Passer = AI_4;
		
		CurrentPoint = 7
		StayPointShooter.Vec = SVector(5.0, 0.0, 0.0)
	end
	
	nTryStepNum		= nExplainStepNum+nExplainStepLen+1;	-- Try하는 부분의 Step 번호
	nResultStepNum	= nTryStepNum+1;	-- Result를 보여주는부분 Step 번호
end

function Character:Init(pAgent)
	if self.bInitial == true then 
		return false
	end
	
	InitStepNum();
	TableNumSet(self.tb_Scenario)
	self.iScenario = 1
	self.bInitial = true;
--	output("%d 캐릭터 초기화", In:GetIsMyID(pAgent));
end

-- Update
function AI_4:UpdateExplain(pAgent)
	-- TODO:AI_4 캐릭터가 ExplainStep에서 호출되는 부분
--[[	output("Explain");
	if(self.iScenario == self.tb_Scenario["Pass_4to5"]) and (In:GetUseBallElapsedTime()>0.3) then		-- 4번AI가 5번AI에게 패스
	--	output("update Pass_4to5");
		self:UpdateAction(MiniAction:PassOut(pAgent), true, self);
	elseif(self.iScenario == self.tb_Scenario["Move_4"]) then	-- 내 캐릭터가 4번인 경우 움직임
	--	output("deltatime %f", fTimeDelta);
		if(fTimeDelta > 0.35) then
			self:UpdateAction(true, true, self);
			return
		end	
		self:UpdateAction(MiniAction:MoveToPoint(pAgent, StayPoints[CurrentPoint].Vec), false, self);
	elseif(self.iScenario == self.tb_Scenario["Shoot_4"]) then	-- 공잡은뒤 일정시간이 지났다면 슛
			stop(pAgent);
		if(In:GetUseBallElapsedTime()>0.5) then
		--	output("update Shoot_4");
			self:UpdateAction(MiniAction:Shoot(pAgent), true, self);
		end
	elseif(self.iScenario == self.tb_Scenario["Move_Init"]) then
		self:UpdateAction(MiniAction:MoveToPoint(pAgent, StayPointAI_4.Vec), false, self);
	else
		stop(pAgent);
	end]]--
end
function AI_5:UpdateExplain(pAgent)
	-- TODO:AI_5 캐릭터가 ExplainStep에서 호출되는 부분
--[[	if(self.iScenario == self.tb_Scenario["Pass_5to4"]) then -- 내 캐릭터가 5번이고 공 잡은후 일정시간 지났다면 패스	
		if (In:GetUseBallElapsedTime()>0.3) then
		--	output("update Pass_5to4");
			self:UpdateAction(MiniAction:PassOut(pAgent), true, self);
		end
	elseif(self.iScenario == self.tb_Scenario["Catch_5"]) and (fTimeDelta > 0.8) then
		self:UpdateAction(MiniAction:CatchBallMove(pAgent), false, self);
	elseif(self.iScenario == self.tb_Scenario["Pass_return"]) then
	--	output("update return");
		self:UpdateAction(MiniAction:PassOut(pAgent), true, self);
	elseif(self.iScenario == self.tb_Scenario["Move_Init"]) then
		self:UpdateAction(MiniAction:MoveToPoint(pAgent, StayPointAI_5.Vec), false, self);
		fTimeDelta = 0;
	else
		stop(pAgent);
	end]]--
end
function Character:UpdateExplain(pAgent)
end

function ChangePoint()
	if(AI_Shooter == AI_4) then	-- 1stage
		CurrentPoint = math.random(1,3);
	elseif(AI_Shooter == AI_6) then -- 2stage
	--	output("stage2")
		CurrentPoint = math.random(4,6);		
		if(math.random(1,2) == 1) then
			bShootFake = false
		else
			bShootFake = true
		end
	elseif(AI_Shooter == AI_5) then --3stage
		CurrentPoint = math.random(7,9);		
		if(math.random(1,2) == 1) then
			bShootFake = false
		else
			bShootFake = true
		end
	end
--	output("CurrentPoint %d", CurrentPoint)
end

bTryPassOut = false;
bTryPassIn = false;
function UpdateTryShooter(pAgent)
	if(MyName(pAgent).iScenario == MyName(pAgent).tb_Scenario["Pass_4to5"]) and (In:GetUseBallElapsedTime()>1.0) then	
	--	output("update Pass_4to5");
	--[[	if(bTryPassOut == true) then
			MyName(pAgent).iScenario = MyName(pAgent).tb_Scenario["Shoot_4"]
			bShootFake = false
			MiniAction:Shoot(pAgent)
		else	]]--	
			output("pass")
			MyName(pAgent):UpdateAction(MiniAction:PassOut(pAgent), true, MyName(pAgent));
			ChangePoint()
	--	end
	elseif(MyName(pAgent).iScenario == MyName(pAgent).tb_Scenario["Move_4"]) then	
		bTryPassOut = true;
		output("move")
		if(bTryPassIn == true) then
			MyName(pAgent).iScenario = MyName(pAgent).tb_Scenario["Shoot_4"]
		else
			if(MiniAction:Move(pAgent, StayPoints[CurrentPoint].Vec) == false) then
				MyName(pAgent).iScenario = MyName(pAgent).tb_Scenario["Shoot_4"]
			end
		end
	elseif(MyName(pAgent).iScenario == MyName(pAgent).tb_Scenario["Shoot_4"]) then	-- 공잡은뒤 일정시간이 지났다면 슛
		if(In:GetUseBallElapsedTime()>0.5) and (In:IsAttachBall(pAgent) == true) and (In:GetBallState() ~= BALLSTATE_PASS) then -- > 0.2) then
			if(bShootFake == true) then
				output("shootfake");
				if(In:GetState(pAgent) ~= STATE_SHOOT) and (temptimer == 0.0) then
					if(MiniAction:ShootFake(pAgent) == true) then
						temptimer = In:GetUseBallElapsedTime()
					end
				elseif(0.8 < In:GetUseBallElapsedTime() - temptimer) then
					bShootFake = false
				end
			else
				output("shoot")
				MiniAction:Shoot(pAgent)
			end
		elseif(In:GetBallState() == BALLSTATE_PASS) then
			stop(pAgent)
		end
	else
		stop(pAgent);
	end
	
	if(In:IsAttachBall(pAgent) == true) and (In:GetState(pAgent) == STATE_MOVE) then
		stop(pAgent)
		MyName(pAgent).iScenario = MyName(pAgent).tb_Scenario["Shoot_4"]
	elseif(In:GetLocation(pAgent):GetX() > 9.5) then
		output("stop")
		stop(pAgent)
		MyName(pAgent).iScenario = MyName(pAgent).tb_Scenario["Shoot_4"]
	end
	if(fTimeDelta > 1.2) then
		output("time shoot")
		MiniAction:Shoot(pAgent);
		MyName(pAgent).iScenario = 1;
	end
end

function UpdateTryPasser(pAgent)	
	if(In:IsAttachBall(pAgent) == true) and (In:GetUseBallElapsedTime()>0.3) then
		if(MiniAction:PassOut(pAgent) == true) then
			MyName(pAgent):UpdateAction(true, true, MyName(pAgent))
			bTryPassIn = true;
		--	AI_Shooter.iScenario = AI_Shooter.tb_Scenario["Shoot_4"]
		--	output("scenario shoot")
		end
	end
	
	if(In:GetBallState() ~= BALLSTATE_LOSE) then
		MyName(pAgent):UpdateAction(MiniAction:Move(pAgent, StayPointPasser.Vec), false, MyName(pAgent));
	else
		MiniAction:CatchBallMove(pAgent)
	end
end

function Character:UpdateTry(pAgent)
	if (self.bIsShooter == true) then
		UpdateTryShooter(pAgent);
	else
		UpdateTryPasser(pAgent);
	end
end


function UpdateResultShooter(pAgent)
	if(MyName(pAgent).iScenario == MyName(pAgent).tb_Scenario["Move_Init"]) then
		MyName(pAgent):UpdateAction(MiniAction:Move(pAgent, StayPointShooter.Vec), false, MyName(pAgent));
	else
		stop(pAgent);
	end
end
function UpdateResultPasser(pAgent)	
	if(In:GetBallState() ~= BALLSTATE_LOSE) then
		MiniAction:Move(pAgent, StayPointPasser.Vec);
	elseif(In:IsAttachBall(pAgent) == true) then
		MiniAction:PassOut(pAgent)
	else
		MiniAction:CatchBallMove(pAgent)
	end
end

function Character:UpdateResult(pAgent)
	bTryPassOut = false;
	bTryPassIn = false;
	if (self.bIsShooter == true) then
		UpdateResultShooter(pAgent);
	else
		UpdateResultPasser(pAgent);
	end
end

-- 루프 돌기전 업데이트
function UpdateStartLoop(dTime)
	if(AI_CHARACTER_NUM ~= 0) then
		fTimeDelta = fTimeDelta + (dTime/AI_CHARACTER_NUM);
	end
end

-- 스텝이 바뀌었을때 호출되는 함수
function StepChange(pAgent)
	fTimeDelta = 0.0;
	if In:GetTutoStep() == nResultStepNum then
		AI_Shooter.iScenario = AI_Shooter.tb_Scenario["Move_Init"];
		AI_Passer.iScenario = AI_Passer.tb_Scenario["Catch_5"];
	elseif In:GetTutoStep() == nTryStepNum then
		AI_Shooter.iScenario = 1;
		AI_Passer.iScenario = 1;
		temptimer = 0.0
	--	CurrentPoint = math.random(1,3);
		nTryShootNum = nTryShootNum+1;
		if(nTryShootNum == 3) then
			AI_Shooter.tb_Scenario = tb_ScenarioShooter_2;
			TableNumSet(AI_Shooter.tb_Scenario);
		end
	end	
	
	bTryPassOut = false;
	bTryPassIn = false;
end

-- 루프 돌고난 후 업데이트
function UpdateEndLoop(dTime)
end

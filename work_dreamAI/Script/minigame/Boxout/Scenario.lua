---------------
-- INCLUDE
---------------

-- 미니게임 공통헤더 포함
--dofile("dreamAI/Script/minigame/Common_Func.lua")
-- 공통 액션파일 포함
--dofile("dreamAI/Script/minigame/Minigame_Action.lua")

--dofile("dreamAI/Script/minigame/Action.lua")
--dofile("dreamAI/Script/minigame/Boxout/PositionAction.lua")
-- AI 캐릭터가 몇명인지
AI_CHARACTER_NUM = 0

StayPoints = 
{
	{ Vec = SVector(11.2, 0.0, 6.5)	},
	{ Vec = SVector(5.0, 0.0, 4.5)	},
	{ Vec = SVector(4.0, 0.0, 0.0)	},
	{ Vec = SVector(5.0, 0.0, -4.5)	},
	{ Vec = SVector(11.2, 0.0, -6.5)},
}
CurrentPoint = 0
GoalPoint = { Vec = SVector(0.0, 0.0, 0.0) }
AI_4Point = { Vec = SVector(8.5, 0.0, -0.2) }

bTryShoot = false;
-----------------
-- DECISION
----------------
tb_Scenario2 = {
				-- TODO:시나리오 추가
				"Move_2",
				"Shoot_2",
				"Stop_2",
				"End",
				}
tb_Scenario4 = {
				-- TODO:시나리오 추가
				"Move_4",
				"Rebound_4",
			--	"Move_return",
			--	"Pass_4",
			--	"CatchMove_4",
				"End",
				}
--AI Character 클래스 생성
AI_2.tb_Scenario = tb_Scenario2;
AI_4.tb_Scenario = tb_Scenario4;
AI_5.tb_Scenario = tb_Scenario4;
AI_6.tb_Scenario = tb_Scenario4;
Shooter = 5

function GetAgentToMark(pAgent)
	return In:GetAgentByID(1)
end

function GetAIPlayer(pAgent)
	return nil
end 

function InitStepNum()
	AI_CHARACTER_NUM = AI_CHARACTER_NUM+1
	if(In:GetTutoStep() == 1) then	-- 첫번째 스테이지
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
		Shooter = 5
	elseif(In:GetTutoStep() == 6) then
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
		Shooter = 4
	elseif(In:GetTutoStep() == 11) then
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
		Shooter = 4
	elseif(In:GetTutoStep() == 16) then
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
	elseif(In:GetTutoStep() == 21) then
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
	end
	
	MyName(In:GetAgentByID(Shooter)).tb_Scenario = tb_Scenario2;
		
	nTryStepNum		= nExplainStepNum+nExplainStepLen+1;	-- Try하는 부분의 Step 번호
	nResultStepNum	= nTryStepNum+1;	-- Result를 보여주는부분 Step 번호
end

-- 캐릭터 초기화
function Character:Init(pAgent)
	if self.bInitial == true then 
		return false
	end
	
	InitStepNum();
	TableNumSet(self.tb_Scenario); -- 생성한 캐릭터 액션 번호 생성
	self.iScenario = 1; -- 시나리오 초기화
	self.bInitial = true; -- 초기화 완성
end

-- Update
-- ExplainUpdate
function AI_2:UpdateExplain(pAgent)
	-- TODO:AI_2 캐릭터가 ExplainStep에서 호출되는 부분
end
function Character:UpdateExplain(pAgent)
	-- TODO:AI_4 캐릭터가 ExplainStep에서 호출되는 부분
end


-- TryUpdate
--[[
function AI_2:UpdateTry(pAgent)
	-- TODO:AI_2 캐릭터가 TryStep에서 호출되는 부분
	if (self.iScenario == self.tb_Scenario["Move_2"]) then -- 현재의 시나리오가 Senario1일경우 아래 행동을 해라
		self:UpdateAction(MiniAction:Move(pAgent, StayPoints[CurrentPoint].Vec), false, self);
	elseif (self.iScenario == self.tb_Scenario["Shoot_2"]) then
		if(bTryShoot == false) then
			if (MiniAction:Shoot(pAgent) == true) then
				self:UpdateAction(true, true, self);
				bTryShoot = true;
			end
		end
	else -- 아무 시나리오에도 해당하지 않는다면 멈춰라
		stop(pAgent);
	end
end
]]--
function ShooterUpdateTry(pAgent)
	-- TODO:AI_2 캐릭터가 TryStep에서 호출되는 부분
	if (MyName(pAgent).iScenario == MyName(pAgent).tb_Scenario["Move_2"]) then -- 현재의 시나리오가 Senario1일경우 아래 행동을 해라
		MyName(pAgent):UpdateAction(MiniAction:Move(pAgent, StayPoints[CurrentPoint].Vec), false, MyName(pAgent));
	elseif (MyName(pAgent).iScenario == MyName(pAgent).tb_Scenario["Shoot_2"]) then
		if(bTryShoot == false) then
			if (MiniAction:Shoot(pAgent) == true) then
				MyName(pAgent):UpdateAction(true, true, MyName(pAgent));
				bTryShoot = true;
			end
		end
	else -- 아무 시나리오에도 해당하지 않는다면 멈춰라
		stop(pAgent);
	end
end
function Character:UpdateTry(pAgent)
	if(In:GetIsMyID(pAgent) == Shooter) then
		ShooterUpdateTry(pAgent)
	else
		if(In:IsAttachBall(pAgent) == true) then
			stop(pAgent);
		else
			PositionAction(pAgent);
		end
	end
end

-- ResultUpdate
function AI_2:UpdateResult(pAgent)
	-- TODO:AI_2 캐릭터가 ResultStep에서 호출되는 부분
	stop(pAgent);
end
function Character:UpdateResult(pAgent)
	stop(pAgent);
end

-- LoopUpdate
-- 루프 돌기전 업데이트
function UpdateStartLoop(dTime)
	-- timedelta 값 누적
	if(AI_CHARACTER_NUM ~= 0) then
		fTimeDelta = fTimeDelta + (dTime/AI_CHARACTER_NUM);
	end
	-- TODO:루프 돌기전에 해야하는 것이 있다면 이곳에 추가해 주세요
end

-- 스텝이 바뀌었을때 호출되는 함수
function StepChange(pAgent)
	nCurrentStepNum = In:GetTutoStep();
	-- TODO:스텝이 변경되었을때 해야하는 것이 있다면 이곳에 추가해 주세요
	Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false);
	stop(pAgent);
	
	if In:GetTutoStep() == nResultStepNum then
		bTryShoot = false;
	elseif In:GetTutoStep() == nTryStepNum then
	--	AI_2.iScenario = 1;
		AI_4.iScenario = 1;
		AI_5.iScenario = 1;
		AI_6.iScenario = 1;
		GoalPoint.Vec = In:GetGoalLocation()-SVector(3.0, 0.0, 0.0);
		CurrentPoint = CurrentPoint+1;
		if(CurrentPoint > 5) then
			CurrentPoint = 1;
		end
	end	
end

-- 루프 돌고난 후 업데이트
function UpdateEndLoop(dTime)
	-- TODO:루프를 돌고난 후 해야하는 것이 있다면 이곳에 추가해 주세요
end

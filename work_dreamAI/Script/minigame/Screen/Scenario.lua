---------------
-- INCLUDE
---------------

-- 미니게임 공통헤더 포함
--dofile("dreamAI/Script/minigame/Common_Func.lua")
-- 공통 액션파일 포함
--dofile("dreamAI/Script/minigame/Minigame_Action.lua")

-- TODO:기타 포함파일이 있다면 여기에 추가해 주세요.
StayPoints = 
{
	{ Vec = SVector(11.2, 0.0, 6.5)	},
	{ Vec = SVector(5.0, 0.0, 4.5)	},
	{ Vec = SVector(4.0, 0.0, 0.0)	},
	{ Vec = SVector(5.0, 0.0, -4.5)	},
	{ Vec = SVector(11.2, 0.0, -6.5)},
}

ExplainArray = {1, 1, 1}

CurrentPoint = 4
PrePoint = 3

-- AI 캐릭터가 몇명인지
AI_CHARACTER_NUM = 0

-----------------
-- DECISION
----------------

-- 시나리오 생성
tb_ScenarioS = {
				-- TODO:시나리오 추가
				-- trystep
				"Move_2",
				-- resultstep
				"Shoot_2",
				"End",
				}
tb_ScenarioM = {
				-- TODO:시나리오 추가
				-- trystep
				"Mark_4",
				"Steal_4",
				--resultstep
				"Stand",
				"End",
				}
tb_ScenarioB = {
				-- TODO:시나리오 추가
				-- trystep
				"Mark",
				"Move",
				"Block",
				--resultstep
				"Stand",
				"End",
				}
--AI Character 클래스 생성
AI_2.tb_Scenario = tb_ScenarioS;
nActiveCharID1 = 0;
nActiveCharID2 = 0;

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
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
		
		nActiveChar1 = AI_4;
		nActiveCharID1 = 4;
		AI_4.tb_Scenario = tb_ScenarioM;
	elseif(In:GetTutoStep() == 6) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
		
		nActiveChar1 = AI_5;
		nActiveCharID1 = 5;
		AI_5.tb_Scenario = tb_ScenarioM;
	elseif(In:GetTutoStep() == 11) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
		
		nActiveChar1 = AI_6;
		nActiveCharID1 = 6;	
		AI_6.tb_Scenario = tb_ScenarioM;
	elseif(In:GetTutoStep() == 16) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
		
		nActiveChar1 = AI_4;
		nActiveChar2 = AI_5;
		nActiveCharID1 = 4;	
		nActiveCharID2 = 5;	
		AI_4.tb_Scenario = tb_ScenarioM;
		AI_5.tb_Scenario = tb_ScenarioB;
	elseif(In:GetTutoStep() == 21) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
		
		nActiveChar1 = AI_4;
		nActiveChar2 = AI_6;
		nActiveCharID1 = 4;	
		nActiveCharID2 = 6;	
		AI_4.tb_Scenario = tb_ScenarioM;
		AI_6.tb_Scenario = tb_ScenarioB;
	end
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
function Character:UpdateExplain(pAgent)
end

-- TryUpdate
function AI_2:UpdateTry(pAgent)
	if(MiniAction:Move(pAgent, StayPoints[CurrentPoint].Vec, self) == false) or (fTimeDelta > 0.5)  then
		output("CurrentPoint %d", CurrentPoint);
		if(CurrentPoint <= 1) then
			NextPoint = 1;
		elseif(CurrentPoint >= 5) then
			NextPoint = -1;
		else
			NextPoint = math.random(-1, 1);
		end			
		PrePoint = NextPoint;
		CurrentPoint = CurrentPoint + NextPoint;
		fTimeDelta = 0.0;
	end
	
	if(nActiveCharID2 ~= 0) then
		if(In:GetState(In:GetAgentByID(nActiveCharID1)) == 28) then
			self:UpdateAction(MiniAction:Shoot(pAgent), true, self);		
		elseif(In:GetState(In:GetAgentByID(nActiveCharID2)) == 28) then
			self:UpdateAction(MiniAction:Shoot(pAgent), true, self);
		end
	end
end

function UpdateTryMark(pAgent, Marker)
	if (Marker.iScenario == Marker.tb_Scenario["Mark_4"]) then
		Marker:UpdateAction(MiniAction:MoveMark(pAgent, 2), false, Marker)	
	elseif (Marker.iScenario == Marker.tb_Scenario["Steal_4"]) then
		output("%f", In:GetDistance(pAgent, In:GetAgentByID(2)));
		if(In:GetDistance(pAgent, In:GetAgentByID(2)) > 1.5) then
			output("Mark");
			Marker.iScenario = Marker.tb_Scenario["Mark_4"];
		elseif(In:GetDistance(pAgent, In:GetAgentByID(2)) > 1.0) then
			Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false);
			Marker:UpdateAction(MiniAction:StealIn(pAgent), true, Marker);
			stop(pAgent);
		else
			Marker:UpdateAction(MiniAction:StealIn(pAgent), true, Marker);
		end
	else -- 아무 시나리오에도 해당하지 않는다면 멈춰라
		stop(pAgent);
	end
end

function UpdateTryBlock(pAgent, Blocker)
	if (Blocker.iScenario == Blocker.tb_Scenario["Mark"]) then
		MiniAction:MoveMark(pAgent, nActiveCharID1);
	elseif (Blocker.iScenario == Blocker.tb_Scenario["Move"]) then
--		Blocker:UpdateAction(MiniAction:Move(pAgent, In:GetBallLocation()), false, Blocker);
		Blocker:UpdateAction(MiniAction:MoveMark(pAgent, 2), false, Blocker);
	elseif (Blocker.iScenario == Blocker.tb_Scenario["Block"]) then
		Blocker:UpdateAction(MiniAction:Block(pAgent), true, Blocker);
	else -- 아무 시나리오에도 해당하지 않는다면 멈춰라
		stop(pAgent);
	end
	
	if(In:GetState(In:GetAgentByID(nActiveCharID1)) == 28) then
		Blocker.iScenario = Blocker.tb_Scenario["Move"]
	end
end

function Character:UpdateTry(pAgent)
	if(nActiveCharID2 ~= In:GetIsMyID(pAgent)) then
		UpdateTryMark(pAgent, self)
	else
		UpdateTryBlock(pAgent, self)
	end
end

-- ResultUpdate
function AI_2:UpdateResult(pAgent)
	-- TODO:AI_2 캐릭터가 ResultStep에서 호출되는 부분
	if (self.iScenario == self.tb_Scenario["Shoot_2"]) and (In:IsAttachBall(pAgent) == true) then
		if(In:GetState(In:GetAgentByID(nActiveCharID1)) == 28) then
			self:UpdateAction(MiniAction:Shoot(pAgent), true, self);
		else
			stop(pAgent);
		end
	else -- 아무 시나리오에도 해당하지 않는다면 멈춰라
		stop(pAgent);
	end
end
function Character:UpdateResult(pAgent)
	stop(pAgent);
end

-- LoopUpdate
-- 루프 돌기전 업데이트
function UpdateStartLoop(dTime)
	-- timedelta 값 누적
	fTimeDelta = fTimeDelta + (dTime/AI_CHARACTER_NUM);
end

-- 스텝이 바뀌었을때 호출되는 함수
function StepChange(pAgent)
	nCurrentStepNum = In:GetTutoStep();
	-- TODO:스텝이 변경되었을때 해야하는 것이 있다면 이곳에 추가해 주세요
	fTimeDelta = 0;
	if In:GetTutoStep() == nResultStepNum then
		AI_2.iScenario = AI_2.tb_Scenario["Shoot_2"];
		nActiveChar1.iScenario = nActiveChar1.tb_Scenario["Stand"];
	elseif In:GetTutoStep() == nTryStepNum then
		AI_2.iScenario = 1;
		nActiveChar1.iScenario = 1;
		if(nActiveChar2 ~= 0) then
			nActiveChar2.iScenario = 1;
		end
	end	
end

-- 루프 돌고난 후 업데이트
function UpdateEndLoop(dTime)
	-- TODO:루프를 돌고난 후 해야하는 것이 있다면 이곳에 추가해 주세요
end

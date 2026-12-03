---------------
-- INCLUDE
---------------

-- 미니게임 공통헤더 포함
--dofile("dreamAI/Script/minigame/Common_Func.lua")
-- 공통 액션파일 포함
--dofile("dreamAI/Script/minigame/Minigame_Action.lua")

--dofile("dreamAI/Script/minigame/Action.lua")
--dofile("dreamAI/Script/minigame/Tipinshoot/PositionAction.lua")

StayPoints = 
{
	{ Vec = SVector(11.2, 0.0, 6.5)	},
	{ Vec = SVector(11.2, 0.0, 4.7)	},
	{ Vec = SVector(6.5, 0.0, 3.5)	},
	{ Vec = SVector(5.0, 0.0, 4.5)	},
	{ Vec = SVector(4.0, 0.0, 0.0)	},
	{ Vec = SVector(6.0, 0.0, 0.0)	},
	{ Vec = SVector(6.5, 0.0, -3.5)	},
	{ Vec = SVector(5.0, 0.0, -4.5)	},
	{ Vec = SVector(11.2, 0.0,-6.5)	},
	{ Vec = SVector(11.2, 0.0,-4.7)	},
}   
CurrentPoint = 0
GoalPoint = { Vec = SVector(0.0, 0.0, 0.0) }
		
-- AI 캐릭터가 몇명인지
AI_CHARACTER_NUM = 0

-----------------
-- DECISION
----------------

-- 시나리오 생성
-- 안쓰는 캐릭터의 시나리오는 지우고 사용하세요.
tb_Scenario2 = {
				"Move_2",
				"Shoot_2",
				"Stop_2",
				"End",
				-- TODO:시나리오 추가
				}
tb_Scenario4 = {
				"Move",
				"MoveRebound",
				"Rebound",
				"Stop",
				"End",
				-- TODO:시나리오 추가
				}
--AI Character 클래스 생성
AI_2.tb_Scenario = tb_Scenario2;
AI_4.tb_Scenario = tb_Scenario4;
AI_5.tb_Scenario = tb_Scenario4;
AI_6.tb_Scenario = tb_Scenario4;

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
		nExplainStepNum	= In:GetTutoStep()	-- 1번부터 설명 시작이며
		nExplainStepLen	= 1	-- 2개의 다이어로그가 있다
	elseif(In:GetTutoStep() == 6) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
	elseif(In:GetTutoStep() == 11) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
	elseif(In:GetTutoStep() == 16) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
	elseif(In:GetTutoStep() == 21) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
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
	-- TODO:캐릭터 초기화 시킬 내용
	TableNumSet(self.tb_Scenario); -- 생성한 캐릭터 액션 번호 생성
	self.iScenario = 1; -- 시나리오 초기화
	self.bInitial = true; -- 초기화 완성
end

-- Update
-- ExplainUpdate
function AI_2:UpdateExplain(pAgent)
	stop(pAgent);
end
function Character:UpdateExplain(pAgent)
	stop(pAgent);
end

-- TryUpdate
function AI_2:UpdateTry(pAgent)
	-- TODO:AI_2 캐릭터가 TryStep에서 호출되는 부분
	if (self.iScenario == self.tb_Scenario["Move_2"]) then
		self:UpdateAction(MiniAction:Move(pAgent, StayPoints[CurrentPoint].Vec), false, self);
	elseif (self.iScenario == self.tb_Scenario["Shoot_2"]) then
		self:UpdateAction(MiniAction:Shoot(pAgent), true, self);
	else -- 아무 시나리오에도 해당하지 않는다면 멈춰라
		stop(pAgent);
	end
end
function Character:UpdateTry(pAgent)
		PositionAction(pAgent);
end

-- ResultUpdate
function Character:UpdateResult(pAgent)
	stop(pAgent);
end

-- LoopUpdate
-- 루프 돌기전 업데이트
function UpdateStartLoop(dTime)
	-- timedelta 값 누적
	fTimeDelta = fTimeDelta + (dTime/AI_CHARACTER_NUM);
	-- TODO:루프 돌기전에 해야하는 것이 있다면 이곳에 추가해 주세요
end

-- 스텝이 바뀌었을때 호출되는 함수
function StepChange(pAgent)
	output("In:GetTutoStep() %d", In:GetTutoStep())
	nCurrentStepNum = In:GetTutoStep();
	-- TODO:스텝이 변경되었을때 해야하는 것이 있다면 이곳에 추가해 주세요
	Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false);
	stop(pAgent);
	
	if In:GetTutoStep() == nResultStepNum then
	elseif In:GetTutoStep() == nTryStepNum then
		AI_2.iScenario = 1;
		AI_4.iScenario = 1;
		AI_5.iScenario = 1;
		AI_6.iScenario = 1;
		GoalPoint.Vec = In:GetGoalLocation();
		GoalPoint.Vec = GoalPoint.Vec-SVector(1.0, 0.0, 0.0);
		CurrentPoint = CurrentPoint+1;
		if(CurrentPoint > 10) then
			CurrentPoint = 1;
		end
	end	
end

-- 루프 돌고난 후 업데이트
function UpdateEndLoop(dTime)
	-- TODO:루프를 돌고난 후 해야하는 것이 있다면 이곳에 추가해 주세요
end

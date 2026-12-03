-- reboundmode
---------------
-- INCLUDE
---------------

-- 미니게임 공통헤더 포함
--dofile("dreamAI/Script/minigame/Common_Func.lua")
-- 블럭모드 액션파일 포함
--dofile("dreamAI/Script/minigame/Minigame_Action.lua")

--dofile("dreamAI/Script/minigame/Action.lua")
--dofile("dreamAI/Script/minigame/Rebound/PositionAction.lua")

AI_CHARACTER_NUM = 0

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


-----------------
-- DECISION
----------------

-- 시나리오 생성
tb_ScenarioShooter = {-- stage
				"Move_4",
				"Shoot_4",
				"Stop",
				"End",
				}
tb_ScenarioPasser = {
				"Move",
				"Rebound",
				--result
				"Catch",
				"Pass",
				}
--AI Character 클래스 생성

AI_4.Frame = 0;
AI_5.Frame = 0;
AI_6.Frame = 0;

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
		
		AI_4.tb_Scenario = tb_ScenarioShooter;
		AI_4.bIsShooter = true;
		AI_Shooter = AI_4;
		AI_5.tb_Scenario = tb_ScenarioPasser;
	--	AI_5.bIsShooter = false;
		AI_Passer1 = AI_5;
		AI_6.tb_Scenario = tb_ScenarioPasser;
		AI_Passer2 = AI_6;
		
		AI_ShooterNum = 4;
	elseif(In:GetTutoStep() == 6) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 7번부터 설명 시작이며
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		
		AI_4.tb_Scenario = tb_ScenarioShooter;
		AI_4.bIsShooter = true;
		AI_Shooter = AI_4;
		AI_5.tb_Scenario = tb_ScenarioPasser;
	--	AI_5.bIsShooter = false;
		AI_Passer1 = AI_5;
		AI_6.tb_Scenario = tb_ScenarioPasser;
		AI_Passer2 = AI_6;	
		
		AI_ShooterNum = 4;	
	elseif(In:GetTutoStep() == 11) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 7번부터 설명 시작이며
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		
		AI_5.tb_Scenario = tb_ScenarioShooter;
		AI_5.bIsShooter = true;
		AI_Shooter = AI_5;
		AI_4.tb_Scenario = tb_ScenarioPasser;
		AI_4.bIsShooter = false;
		AI_Passer1 = AI_4;
		AI_6.tb_Scenario = tb_ScenarioPasser;
		AI_Passer2 = AI_6;	
		
		AI_ShooterNum = 5;	
	elseif(In:GetTutoStep() == 16) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 7번부터 설명 시작이며
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		
		AI_4.tb_Scenario = tb_ScenarioShooter;
		AI_4.bIsShooter = true;
		AI_Shooter = AI_4;
		AI_5.tb_Scenario = tb_ScenarioPasser;
		AI_5.bIsShooter = false;
		AI_6.tb_Scenario = tb_ScenarioPasser;
		AI_6.bIsShooter = false;
		AI_Passer1 = AI_5;
		AI_Passer2 = AI_6;	
		
		AI_ShooterNum = 4;	
	elseif(In:GetTutoStep() == 21) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 7번부터 설명 시작이며
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		
		AI_4.tb_Scenario = tb_ScenarioShooter;
		AI_4.bIsShooter = true;
		AI_Shooter = AI_4;
		AI_6.tb_Scenario = tb_ScenarioPasser;
		AI_6.bIsShooter = false;
		AI_5.tb_Scenario = tb_ScenarioPasser;
		AI_5.bIsShooter = false;
		AI_Passer1 = AI_6;
		AI_Passer2 = AI_5;	
		
		AI_ShooterNum = 4;	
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
	-- TODO:AI_4 캐릭터가 ExplainStep에서 호출되는 부분
	stop(pAgent);
end

-- TryUpdate
function UpdateTryShooter(pAgent)
	if(MyName(pAgent).iScenario == MyName(pAgent).tb_Scenario["Move_4"]) then		-- 4번AI 움직임
		MyName(pAgent):UpdateAction(MiniAction:Move(pAgent, StayPoints[CurrentPoint].Vec), false, MyName(pAgent));
	elseif(MyName(pAgent).iScenario == MyName(pAgent).tb_Scenario["Shoot_4"]) then	-- 내 캐릭터가 4번인 경우 슛
		output("update Shoot_4");
		MyName(pAgent):UpdateAction(MiniAction:Shoot(pAgent), true, MyName(pAgent));
	else
		stop(pAgent);
	end
end
function UpdateTryPasser(pAgent)	
	if(MyName(pAgent).iScenario == MyName(pAgent).tb_Scenario["Move"]) then
		MyName(pAgent):UpdateAction(MiniAction:Move(pAgent, SVector(11.0, 0.0, 0.0)), false, MyName(pAgent));
	elseif(In:IsAttachBall(pAgent) == true) then
		stop(pAgent);
	else
		PositionAction(pAgent);
	end
end
function Character:UpdateTry(pAgent)
	-- TODO:AI_4 캐릭터가 TryStep에서 호출되는 부분
	if (self.bIsShooter == true) then
		UpdateTryShooter(pAgent);
	else
		UpdateTryPasser(pAgent);
	end
end

-- ResultUpdate

function UpdateResultShooter(pAgent)
	stop(pAgent);
end
function UpdateResultPasser(pAgent)
	if (MyName(pAgent).iScenario == MyName(pAgent).tb_Scenario["Catch"]) then
		MyName(pAgent):UpdateAction(MiniAction:CatchBallMove(pAgent), false, MyName(pAgent));
	end
	
	if(In:IsAttachBall(pAgent)==true) then
		if(MiniAction:PassOut(pAgent) == true) then
			MyName(pAgent).iScenario = MyName(pAgent).tb_Scenario["Move"];
		end
	elseif(MyName(pAgent).iScenario == MyName(pAgent).tb_Scenario["Move"]) then
		MyName(pAgent):UpdateAction(MiniAction:Move(pAgent, SVector(11.0, 0.0, 0.0)), true, MyName(pAgent))
	elseif(MyName(pAgent).iScenario == MyName(pAgent).tb_Scenario["Rebound"]) then
		stop(pAgent);
	end
	
	AttachPlayer = In:GetAttachBallPlayer()
	if(AttachPlayer ~= nil)then
		if(In:GetIsMyID(AttachPlayer) == AI_ShooterNum) then
			stop(pAgent);
		end
	end
end
function Character:UpdateResult(pAgent)
	-- TODO:AI_4 캐릭터가 TryStep에서 호출되는 부분
	if (self.bIsShooter == true) then
		UpdateResultShooter(pAgent);
	else
		UpdateResultPasser(pAgent);
	end
end
-- LoopUpdate
-- 루프 돌기전 업데이트
function UpdateStartLoop(dTime)
	if(AI_CHARACTER_NUM ~= 0) then
		fTimeDelta = fTimeDelta + (dTime/AI_CHARACTER_NUM);
	end
end

-- 스텝이 바뀌었을때 호출되는 함수
function StepChange(pAgent)
	fTimeDelta = 0;
	if In:GetTutoStep() == nResultStepNum then
	--	AI_Shooter.iScenario = AI_Shooter.tb_Scenario["Catch_4"];
		AI_Passer1.iScenario = AI_Passer1.tb_Scenario["Catch"];
		AI_Passer2.iScenario = AI_Passer1.tb_Scenario["Catch"];
	elseif In:GetTutoStep() == nTryStepNum then
		AI_Shooter.iScenario = 1;
		AI_Passer1.iScenario = 1;
		AI_Passer2.iScenario = 1;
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

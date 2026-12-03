---------------
-- INCLUDE
---------------

-- 미니게임 공통헤더 포함
--dofile("dreamAI/Script/minigame/Common_Func.lua")
-- 공통 액션파일 포함
--dofile("dreamAI/Script/minigame/Minigame_Action.lua")

--dofile("dreamAI/Script/minigame/Action.lua")
--dofile("dreamAI/Script/minigame/Divecatch/PositionAction.lua")

-- AI 캐릭터가 몇명인지
AI_CHARACTER_NUM = 0

-----------------
-- DECISION
----------------

-- 시나리오 생성
-- 안쓰는 캐릭터의 시나리오는 지우고 사용하세요.
tb_ScenarioShooter = {
				-- TODO:시나리오 추가
				"Shoot",
				"Stop",
				"End",
				}
tb_ScenarioPasser = {
				-- TODO:시나리오 추가
				"Pass",
				"Catch",
				"End",
				}


function GetAgentToMark(pAgent)
	if(In:GetIsMyID(pAgent) == iBlocker) then
		return In:GetAgentByID(2)
	else	
		return In:GetAgentByID(1)
	end
end

function GetAIPlayer(pAgent)
	return nil
end 

function InitStepNum()
	AI_CHARACTER_NUM = AI_CHARACTER_NUM+1
	if(In:GetTutoStep() == 1) then	-- 첫번째 스테이지
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 1번부터 설명 시작이며
		nExplainStepLen	= 1	-- 2개의 다이어로그가 있다
		
		AI_2.tb_Scenario = tb_ScenarioShooter;
		AI_2.bIsShooter = true;
		iBlocker = 6;
		MoveElapsedTime = 0.0
--		AI_4.tb_Scenario = tb_ScenarioPasser;
--		AI_4.bIsShooter = false;
	elseif(In:GetTutoStep() == 6) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 7번부터 설명 시작이며
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		
		AI_2.tb_Scenario = tb_ScenarioShooter;
		AI_2.bIsShooter = true;
		iBlocker = 6;
		MoveElapsedTime = 0.0
--		AI_5.tb_Scenario = tb_ScenarioPasser;
--		AI_5.bIsShooter = false;
	elseif(In:GetTutoStep() == 11) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 7번부터 설명 시작이며
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		
		AI_2.tb_Scenario = tb_ScenarioShooter;
		AI_2.bIsShooter = true;
		AI_4.tb_Scenario = tb_ScenarioPasser;
		AI_4.bIsShooter = false;
		iBlocker = 6;
		MoveElapsedTime = 0.8
	elseif(In:GetTutoStep() == 16) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 7번부터 설명 시작이며
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		
		AI_2.tb_Scenario = tb_ScenarioShooter;
		AI_2.bIsShooter = true;
		AI_5.tb_Scenario = tb_ScenarioPasser;
		AI_5.bIsShooter = false;
		iBlocker = 6;
		MoveElapsedTime = 0.5
--		AI_4.tb_Scenario = tb_ScenarioPasser;
--		AI_4.bIsShooter = false;
	elseif(In:GetTutoStep() == 21) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 7번부터 설명 시작이며
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		
		AI_2.tb_Scenario = tb_ScenarioShooter;
		AI_2.bIsShooter = true;
		AI_6.tb_Scenario = tb_ScenarioPasser;
		AI_6.bIsShooter = false;
		iBlocker = 4;
		MoveElapsedTime = 0.3
--		AI_5.tb_Scenario = tb_ScenarioPasser;
--		AI_5.bIsShooter = false;
	end
	
	nTryStepNum		= nExplainStepNum+nExplainStepLen+1;	-- Try하는 부분의 Step 번호
	nResultStepNum	= nTryStepNum+1;	-- Result를 보여주는부분 Step 번호
end
--AI Character 클래스 생성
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
-- 주의 : Explain을 사용하지 않는다고해서 UpdateExplain을 다 지우면 안됩니다.
-- 캐릭터가 있다면 반드시 해당하는 Update 루프는 남기고 나머지는 지워주세요
-- ex) AI_2 번과 AI_4번을 사용한다면 해당하는 Explain, Try, Result는 남겨두고 나머지 AI_2, AI_5, AI_6에 해당하는 함수는 지워주면 됩니다. 

-- ExplainUpdate
function Character:UpdateExplain(pAgent)
	-- TODO:AI_4 캐릭터가 ExplainStep에서 호출되는 부분
	stop(pAgent);
end


-- TryUpdate
function UpdateTryShooter(pAgent, Shooter)
	if (Shooter.iScenario == Shooter.tb_Scenario["Shoot"]) and (In:IsAttachBall(pAgent)==true) then -- 현재의 시나리오가 Senario1일경우 아래 행동을 해라
		Shooter:UpdateAction(MiniAction:Shoot(pAgent), true, Shooter);
	else -- 아무 시나리오에도 해당하지 않는다면 멈춰라
		stop(pAgent);
	end
end
function UpdateTryPasser(pAgent, Passer)
	if (In:IsAttachBall(pAgent)==true)then
		if(In:CheckSkill(pAgent,SKILL_DIRECTPASS)) then
			MiniAction:DirectPassOut(pAgent, GF_KEYCODE_E);
		end
			MiniAction:PassOut(pAgent);
	elseif(0.0 == In:GetLoseBallElapsedTime()) or (MoveElapsedTime < In:GetLoseBallElapsedTime()) then
		PositionAction(pAgent);
	else
	--	MiniAction:CatchBallMove(pAgent);
		stop(pAgent);
	end
end

bTryBlock = false
function UpdateTryBlocker(pAgent, Blocker)
	if(In:GetState(pAgent) == STATE_BLOCK) then
		bTryBlock = true
	end
	
	if (StartP2(pAgent)==true and StartP3(pAgent)==true) or StartP5(pAgent)==true then
		output("loseballtime %f", In:GetLoseBallElapsedTime())
		if(bTryBlock == false) and (1.0 < In:GetLoseBallElapsedTime()) then
			Common(pAgent)
		elseif(bTryBlock == true) and (1.5 < In:GetLoseBallElapsedTime()) then
			Common(pAgent)
		end
	elseif StartP4(pAgent)==true then
		PositionAction(pAgent)
	end
end

function Character:UpdateTry(pAgent)
	-- TODO:AI_4 캐릭터가 TryStep에서 호출되는 부분
	if (In:GetIsMyID(pAgent) == iBlocker) then
		UpdateTryBlocker(pAgent, self);
	elseif (self.bIsShooter == true) then
		UpdateTryShooter(pAgent, self);
	else
		UpdateTryPasser(pAgent, self);
	end
end

-- ResultUpdate
function Character:UpdateResult(pAgent)
	-- TODO:AI_4 캐릭터가 ResultStep에서 호출되는 부분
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
	nCurrentStepNum = In:GetTutoStep();
	-- TODO:스텝이 변경되었을때 해야하는 것이 있다면 이곳에 추가해 주세요
	fTimeDelta = 0;
	if In:GetTutoStep() == nResultStepNum then
	--	AI_4.iScenario = AI_4.tb_Scenario["Stand_4"];
	elseif In:GetTutoStep() == nTryStepNum then
		AI_2.iScenario = 1;
		AI_4.iScenario = 1;
		AI_5.iScenario = 1;
		AI_6.iScenario = 1;
	end	
end

-- 루프 돌고난 후 업데이트
function UpdateEndLoop(dTime)
	-- TODO:루프를 돌고난 후 해야하는 것이 있다면 이곳에 추가해 주세요
end

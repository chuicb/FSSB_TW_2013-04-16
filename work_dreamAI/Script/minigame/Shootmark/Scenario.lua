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
	{ Vec = SVector(11.2, 0.0, 4.0)	},
	{ Vec = SVector(8.0, 0.0, 3.0)	},
	{ Vec = SVector(6.0, 0.0, 0.0)	},
	{ Vec = SVector(8.0, 0.0, -3.0)	},
	{ Vec = SVector(11.2, 0.0, -4.0)},
}
CurrentPoint = 3


AI_CHARACTER_NUM = 0
PASS_TRY_NUM	 = 0
nPassTryNum = 0;
-----------------
-- DECISION
----------------

-- 시나리오 생성
-- 안쓰는 캐릭터의 시나리오는 지우고 사용하세요.
tb_ScenarioShooter = {
				-- TODO:시나리오 추가
				"Pass_4",
				"Shoot_4",
			--	"Stand_4",
				"End",
				}
tb_ScenarioPasser = {
				-- TODO:시나리오 추가
			--	"Pass_5",
				"Move_Return",
				"End",
				}
--AI Character 클래스 생성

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
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		
		AI_4.tb_Scenario = tb_ScenarioShooter;
		AI_4.bIsShooter = true;
		AI_Shooter = AI_4;
		AI_6.tb_Scenario = tb_ScenarioPasser;
		AI_6.bIsShooter = false;
	elseif(In:GetTutoStep() == 6) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 7번부터 설명 시작이며
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		
		AI_5.tb_Scenario = tb_ScenarioShooter;
		AI_5.bIsShooter = true;
		AI_Shooter = AI_5;
		AI_6.tb_Scenario = tb_ScenarioPasser;
		AI_6.bIsShooter = false;
	elseif(In:GetTutoStep() == 11) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 7번부터 설명 시작이며
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		
		AI_6.tb_Scenario = tb_ScenarioShooter;
		AI_6.bIsShooter = true;
		AI_Shooter = AI_6;
		AI_4.tb_Scenario = tb_ScenarioPasser;
		AI_4.bIsShooter = false;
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
function Character:UpdateExplain(pAgent)
	-- TODO:AI_4 캐릭터가 ExplainStep에서 호출되는 부분
end


-- TryUpdate
function UpdateTryShooter(pAgent, AI_)	
	if (AI_.iScenario == AI_.tb_Scenario["Pass_4"]) then
		if (In:IsAttachBall(pAgent)) then
		--	output("pass4");
			stop(pAgent);
		--	Out:SendKeycode(pAgent, GF_KEYCODE_A, true)
			MiniAction:PassOut(pAgent);
		end
	elseif (AI_.iScenario == AI_.tb_Scenario["Shoot_4"]) then
		--	Out:SendKeycode(pAgent, GF_KEYCODE_A, false)
		if (In:IsAttachBall(pAgent) == true) and (0.5 <= In:GetUseBallElapsedTime()) then
			MiniAction:Shoot(pAgent);
		else
		--	Out:SendKeycode(pAgent, GF_KEYCODE_A, true)
			stop(pAgent)
		end
	else -- 아무 시나리오에도 해당하지 않는다면 멈춰라
	--	stop(pAgent);
	end
	
	if (In:IsAttachBall(pAgent)) then
		if(In:GetUseBallElapsedTime() <= 0.5) then
		MiniAction:Move(pAgent, In:GetGoalLocation())
		end
	elseif(MiniAction:Move(pAgent, StayPoints[CurrentPoint].Vec) == false) then
	--	output("stop")
	--	stop(pAgent)
		if(CurrentPoint == 1) then
			NextPoint = 1;
		elseif(CurrentPoint == 5) then
			NextPoint = -1;
		else
			NextPoint = math.random(-1, 1);
		end			
		CurrentPoint = CurrentPoint + NextPoint;
	end
end

function UpdateTryPasser(pAgent, AI_)
	if (In:GetBallState() == BALLSTATE_LOSE) then
		MiniAction:CatchBallMove(pAgent);
		
	elseif(In:IsAttachBall(pAgent) == true) then
		AI_:UpdateAction(MiniAction:Move(pAgent, SVector(10.0, 0.0, 0.0)), false);
		if(In:GetUseBallElapsedTime() > 1.5) then
			MiniAction:PassOut(pAgent);
			nPassTryNum = nPassTryNum+1;
			if(nPassTryNum >= PASS_TRY_NUM) then
				output("shoot");
				AI_Shooter.iScenario = AI_Shooter.tb_Scenario["Shoot_4"];
				fTimeDelta = 0.0;
				nPassTryNum = 1
			end
		end
	else -- 아무 시나리오에도 해당하지 않는다면 멈춰라
		stop(pAgent);
	end
	
end

function Character:UpdateTry(pAgent)
	if (self.bIsShooter == true) then
		UpdateTryShooter(pAgent, self);
	else
		UpdateTryPasser(pAgent, self);
	end
end

-- ResultUpdate
function UpdateResultShooter(pAgent, AI_)
	stop(pAgent);
end
function UpdateResultPasser(pAgent, AI_)
	if (In:IsAttachBall(pAgent) == true) then
		AI_:UpdateAction(MiniAction:PassOut(pAgent), true, AI_)
	elseif (In:GetBallState() == BALLSTATE_LOSE) then
		if (MiniAction:CatchBallMove(pAgent) == false) then
			AI_.iScenario = AI_.tb_Scenario["Pass_4"];
			stop(pAgent);
		end
	elseif (AI_.iScenario == AI_.tb_Scenario["Move_Return"]) then
		AI_:UpdateAction(MiniAction:Move(pAgent, SVector(10.0, 0.0, 0.0)), false);
	else
		stop(pAgent);
	end
end
function Character:UpdateResult(pAgent)
	-- TODO:AI_4 캐릭터가 ResultStep에서 호출되는 부분
	if (self.bIsShooter == true) then
		UpdateResultShooter(pAgent, self);
	else
		UpdateResultPasser(pAgent, self);
	end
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
	fTimeDelta = 0.0;
	if In:GetTutoStep() == nResultStepNum then
	elseif In:GetTutoStep() == nTryStepNum then
		AI_Shooter.iScenario = 1;
		if (AI_Shooter == AI_4) then
			PASS_TRY_NUM = math.random(0, 1);
		elseif (AI_Shooter == AI_5) then
			PASS_TRY_NUM = math.random(0, 2);
		else		
			PASS_TRY_NUM = math.random(0, 3);
		end
		
		output("PASS_TRY_NUM %d", PASS_TRY_NUM);
	end	
end

-- 루프 돌고난 후 업데이트
function UpdateEndLoop(dTime)
	-- TODO:루프를 돌고난 후 해야하는 것이 있다면 이곳에 추가해 주세요
end

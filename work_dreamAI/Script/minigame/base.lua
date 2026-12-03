---------------
-- INCLUDE
---------------

-- 미니게임 공통헤더 포함
--dofile("dreamAI/Script/minigame/Common_Func.lua")
-- 공통 액션파일 포함
--dofile("dreamAI/Script/minigame/Minigame_Action.lua")

-- TODO:기타 포함파일이 있다면 여기에 추가해 주세요.

-- 아래 변수를 반드시 채워주세요
-- Explain하는 부분의 번호
nExplainStepNum	= 2	-- 2번부터 설명 시작이며
nExplainStepLen	= 2	-- 2개의 다이어로그가 있다
-- Try하는 부분의 Step 번호
nTryStepNum		= 4
-- Result를 보여주는부분 Step 번호
nResultStepNum	= 5

-- AI 캐릭터가 몇명인지
AI_CHARACTER_NUM = 0

-- common function 재정의
function GetAgentToMark(pAgent)
	return In:GetAgentByID(1)
end

function GetAIPlayer(pAgent)
	return nil
end 

function AIPeriod(pos)
	return 2
end

-----------------
-- DECISION
----------------

-- 시나리오 생성
-- 안쓰는 캐릭터의 시나리오는 지우고 사용하세요.
tb_Scenario2 = {
				-- TODO:시나리오 추가
				"End",
				}
tb_Scenario3 = {
				-- TODO:시나리오 추가
				"End",
				}
tb_Scenario4 = {
				-- TODO:시나리오 추가
				"End",
				}
tb_Scenario5 = {
				-- TODO:시나리오 추가
				"End",
				}
tb_Scenario6 = {
				-- TODO:시나리오 추가
				"End",
				}
--AI Character 클래스 생성
AI_2.tb_Scenario = tb_Scenario2;
AI_3.tb_Scenario = tb_Scenario3;
AI_4.tb_Scenario = tb_Scenario4;
AI_5.tb_Scenario = tb_Scenario5;
AI_6.tb_Scenario = tb_Scenario6;

-- step 초기화
function InitStepNum()
	AI_CHARACTER_NUM = AI_CHARACTER_NUM+1
	
	if(In:GetTutoStep() == 1) then	-- 첫번째 스테이지
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
		
	elseif(In:GetTutoStep() == 6) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
		
	elseif(In:GetTutoStep() == 11) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
		
	elseif(In:GetTutoStep() == 16) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
		
	elseif(In:GetTutoStep() == 21) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
		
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
-- 주의 : Explain을 사용하지 않는다고해서 UpdateExplain을 다 지우면 안됩니다.
-- 캐릭터가 있다면 반드시 해당하는 Update 루프는 남기고 나머지는 지워주세요
-- ex) AI_2 번과 AI_4번을 사용한다면 해당하는 Explain, Try, Result는 남겨두고 나머지 AI_2, AI_5, AI_6에 해당하는 함수는 지워주면 됩니다. 

-- ExplainUpdate
function AI_2:UpdateExplain(pAgent)
	-- TODO:AI_2 캐릭터가 ExplainStep에서 호출되는 부분
end
function AI_3:UpdateExplain(pAgent)
	-- TODO:AI_3 캐릭터가 ExplainStep에서 호출되는 부분
end
function AI_4:UpdateExplain(pAgent)
	-- TODO:AI_4 캐릭터가 ExplainStep에서 호출되는 부분
end
function AI_5:UpdateExplain(pAgent)
	-- TODO:AI_5 캐릭터가 ExplainStep에서 호출되는 부분
end
function AI_6:UpdateExplain(pAgent)
	-- TODO:AI_6 캐릭터가 ExplainStep에서 호출되는 부분
end


-- TryUpdate
function AI_2:UpdateTry(pAgent)
	-- TODO:AI_2 캐릭터가 TryStep에서 호출되는 부분
	
--	 ex)
--[[	if (self.iScenario == self.tb_Scenario["Senario1"]) then -- 현재의 시나리오가 Senario1일경우 아래 행동을 해라
		self:UpdateAction(MiniAction:PassOut(pAgent), true, self);	-- PassOutAction함수가 true를 반환하면 내 시나리오를 1 증가시켜라 (UpdateAction 함수의 인자만 변경하여 사용하세요)
	else -- 아무 시나리오에도 해당하지 않는다면 멈춰라
		stop(pAgent);
	end]]--
end
function AI_3:UpdateTry(pAgent)
	-- TODO:AI_3 캐릭터가 TryStep에서 호출되는 부분
end
function AI_4:UpdateTry(pAgent)
	-- TODO:AI_4 캐릭터가 TryStep에서 호출되는 부분
end
function AI_5:UpdateTry(pAgent)
	-- TODO:AI_5 캐릭터가 TryStep에서 호출되는 부분
end
function AI_6:UpdateTry(pAgent)
	-- TODO:AI_6 캐릭터가 TryStep에서 호출되는 부분
end

-- ResultUpdate
function AI_2:UpdateResult(pAgent)
	-- TODO:AI_2 캐릭터가 ResultStep에서 호출되는 부분
end
function AI_3:UpdateResult(pAgent)
	-- TODO:AI_3 캐릭터가 ResultStep에서 호출되는 부분
end
function AI_4:UpdateResult(pAgent)
	-- TODO:AI_4 캐릭터가 ResultStep에서 호출되는 부분
end
function AI_5:UpdateResult(pAgent)
	-- TODO:AI_5 캐릭터가 ResultStep에서 호출되는 부분
end
function AI_6:UpdateResult(pAgent)
	-- TODO:AI_6 캐릭터가 ResultStep에서 호출되는 부분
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
	if In:GetTutoStep() == nResultStepNum then
	elseif In:GetTutoStep() == nTryStepNum then
		AI_2.iScenario = 1;
		AI_3.iScenario = 1;
		AI_4.iScenario = 1;
		AI_5.iScenario = 1;
		AI_6.iScenario = 1;
	end	
end

-- 루프 돌고난 후 업데이트
function UpdateEndLoop(dTime)
	-- TODO:루프를 돌고난 후 해야하는 것이 있다면 이곳에 추가해 주세요
end

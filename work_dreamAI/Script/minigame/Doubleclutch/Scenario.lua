---------------
-- INCLUDE
---------------

-- 미니게임 공통헤더 포함
--dofile("dreamAI/Script/minigame/Common_Func.lua")
-- 공통 액션파일 포함
--dofile("dreamAI/Script/minigame/Minigame_Action.lua")

--dofile("dreamAI/Script/minigame/Action.lua")
--dofile("dreamAI/Script/minigame/Doubleclutch/PositionAction.lua")

-- 아래 변수를 반드시 채워주세요
-- Explain하는 부분의 번호
AI_CHARACTER_NUM = 0
DIST_MARKLENGTH_MIN = 0.0
-----------------
-- DECISION
----------------

-- 시나리오 생성
-- 안쓰는 캐릭터의 시나리오는 지우고 사용하세요.
tb_Scenario4 = {
				-- TODO:시나리오 추가
				"Mark_4",
				"Steal_4",
				"End",
				}
--AI Character 클래스 생성
AI_4.tb_Scenario = tb_Scenario4;
AI_5.tb_Scenario = tb_Scenario4;
AI_6.tb_Scenario = tb_Scenario4;

function GetAgentToMark(pAgent)
	return In:GetAgentByID(1)
end

function GetAIPlayer(pAgent)
	return nil
end 

marker = 4
blocker = 6

function InitStepNum()
	AI_CHARACTER_NUM = AI_CHARACTER_NUM+1
	
	if(In:GetTutoStep() == 1) then	-- 첫번째 스테이지
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 1번부터 설명 시작이며
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		marker = 4
		blocker = 6
	elseif(In:GetTutoStep() == 6) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
		marker = 5
		blocker = 6
	elseif(In:GetTutoStep() == 11) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1
		marker = 6
		blocker = 4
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
	stop(pAgent)
end


-- TryUpdate
blockcount = 0
function UpdateBlocker(pAgent)
	--Dist1 = In:GetDistance(In:GetAgentByID(1), In:GetAgentByID(marker))
	--Dist2 = In:GetDistance(In:GetAgentByID(1), In:GetAgentByID(blocker))
	--if(In:GetDistance(In:GetAgentByID(1), In:GetAgentByID(marker)) < 2.0) then
	--	stop(pAgent);
	--elseif(Dist2<Dist1)
	--	PositionAction(pAgent);
	--end
	dist = In:GetGoalLocation() - In:GetLocation(In:GetAgentByID(1))
	
	if(MiniAction:Move(pAgent, SVector(10.0, 0.0, 0.0)) == false) then
		if(dist:Length() < 3.0) then
		--	PositionAction(pAgent, false)
			if(In:GetState(In:GetAgentByID(1)) == STATE_SHOOT) and (blockcount < 2) then
				BlockAction(pAgent)
				blockcount = blockcount+1
			end
		else
			blockcount = 0
			stop(pAgent)
		end
	end
end

function UpdateMarker(pAgent)
	dist = In:GetGoalLocation() - In:GetLocation(In:GetAgentByID(1))
	if(MyName(pAgent).iScenario == MyName(pAgent).tb_Scenario["Move"]) then
		MyName(pAgent):UpdateAction(MiniAction:Move(pAgent, SVector(11.0, 0.0, 0.0)), false, MyName(pAgent));
	elseif(In:IsAttachBall(pAgent) == true) then
		stop(pAgent);
	elseif(dist:Length() < 3.0) then
		stop(pAgent)
	else
		PositionAction(pAgent, true);
	end
	
--[[	output("%f", In:GetDistance(pAgent, In:GetAgentByID(1)))
	if(In:GetDistance(pAgent, In:GetAgentByID(1)) < 1.2) then
		MiniAction:FaceUp(pAgent)
	elseif(1.4 < In:GetDistance(pAgent, In:GetAgentByID(1))) then
		Out:SendKeycode(pAgent, GF_KEYCODE_W, false)
	end]]--
end

function Character:UpdateTry(pAgent)
	-- TODO:AI_4 캐릭터가 TryStep에서 호출되는 부분	
	if(In:GetIsMyID(pAgent) == marker) then
		UpdateMarker(pAgent)
	elseif(In:GetIsMyID(pAgent) == blocker) then
		UpdateBlocker(pAgent)
	end
end

-- ResultUpdate
function Character:UpdateResult(pAgent)
	-- TODO:AI_4 캐릭터가 ResultStep에서 호출되는 부분
	stop(pAgent)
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
end

-- 루프 돌고난 후 업데이트
function UpdateEndLoop(dTime)
end

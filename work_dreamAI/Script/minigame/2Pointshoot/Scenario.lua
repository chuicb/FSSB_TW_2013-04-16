---------------
-- INCLUDE
---------------

-- 미니게임 공통헤더 포함
--dofile("dreamAI/Script/minigame/Common_Func.lua")
-- 공통 액션파일 포함
--dofile("dreamAI/Script/minigame/Minigame_Action.lua")

--dofile("dreamAI/Script/minigame/Action.lua")
--dofile("dreamAI/Script/minigame/Boxout/PositionAction.lua")
-- TODO:기타 포함파일이 있다면 여기에 추가해 주세요.

-- AI 캐릭터가 몇명인지
AI_CHARACTER_NUM = 0

-----------------
-- DECISION
----------------

-- 시나리오 생성
tb_Scenario2 = {
				-- TODO:시나리오 추가
				"Pass_2to1",
				"CatchBall_2",
				"Move_2",
				"End",
				}
tb_Scenario4 = {
				-- TODO:시나리오 추가
				"Mark_4",
				"Stand_4",
				"End",
				}
--AI Character 클래스 생성
AI_2.tb_Scenario = tb_Scenario2;
AI_4.tb_Scenario = tb_Scenario4;
AI_5.tb_Scenario = tb_Scenario4;
AI_6.tb_Scenario = tb_Scenario4;

markcharacter = 1;
ANGLE_Evade = 60.

DIST_MARKLENGTH_MIN = 0.5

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
		nExplainStepLen	= 1	-- 3개의 다이어로그가 있다
		
	elseif(In:GetTutoStep() == 6) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()
		nExplainStepLen	= 1	
		
	elseif(In:GetTutoStep() == 11) then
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
-- ExplainUpdate
function Character:UpdateExplain(pAgent)
	stop(pAgent);
end


-- TryUpdate
function AI_2:UpdateTry(pAgent)	
	if(In:IsAttachBall(pAgent) == true) then
		MiniAction:PassOut(pAgent);
	elseif(In:GetBallState() == BALLSTATE_LOSE) then
		MiniAction:CatchBallMove(pAgent);
	else
		MiniAction:Move(pAgent, SVector(10.0, 0.0, 0.0));
	end
	
end
function Character:UpdateTry(pAgent)
	Loc = In:GetLocation(pAgent)
	UserLoc = In:GetLocation(In:GetAgentByID(1))
	tempLoc = Loc-UserLoc;
	
	output("%d", Loc:GetZ())
	if Loc:GetZ() < -1. then
		pAgent:SetzDir(1.)
	end
	if Loc:GetZ() > 1. then
		pAgent:SetzDir(-1.)
	end
	
	attachballplayer = In:GetAttachBallPlayer();
	
	if(tempLoc:Length() < -1.8) or (1.8 < tempLoc:Length()) then
		markcharacter = 1;
	elseif(attachballplayer ~= 0) and (attachballplayer ~= nil) then
		if(In:GetIsMyID(attachballplayer) ~= 1) then
			markcharacter = 2;
		else
			markcharacter = 1;
		end
	else
		markcharacter = 1;
	end
	
	if (self.iScenario == self.tb_Scenario["Mark_4"]) then
		MiniAction:MoveMark(pAgent, markcharacter);
	end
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
end

-- 스텝이 바뀌었을때 호출되는 함수
function StepChange(pAgent)
	nCurrentStepNum = In:GetTutoStep();
	-- TODO:스텝이 변경되었을때 해야하는 것이 있다면 이곳에 추가해 주세요
	fTimeDelta = 0;
	if In:GetTutoStep() == nResultStepNum then
		AI_4.iScenario = AI_4.tb_Scenario["Stand_4"];
		AI_5.iScenario = AI_5.tb_Scenario["Stand_4"];
		AI_6.iScenario = AI_6.tb_Scenario["Stand_4"];
	elseif In:GetTutoStep() == nTryStepNum then
	--	AI_2.iScenario = 1;
		AI_4.iScenario = 1;
		AI_5.iScenario = 1;
		AI_6.iScenario = 1;
	end	
end

-- 루프 돌고난 후 업데이트
function UpdateEndLoop(dTime)
	-- TODO:루프를 돌고난 후 해야하는 것이 있다면 이곳에 추가해 주세요
end

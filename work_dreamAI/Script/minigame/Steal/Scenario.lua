---------------
-- INCLUDE
---------------

-- 미니게임 공통헤더 포함
--dofile("dreamAI/Script/minigame/Common_Func.lua")
-- 공통 액션파일 포함
--dofile("dreamAI/Script/minigame/Minigame_Action.lua")

-- Explain하는 부분의 번호
nExplainStepNum	= 2	-- 2번부터 설명 시작이며
nExplainStepLen	= 2	-- 2개의 다이어로그가 있다
-- Try하는 부분의 Step 번호
nTryStepNum		= 4
-- Result를 보여주는부분 Step 번호
nResultStepNum	= 5


-- AI 캐릭터가 몇명인지
AI_CHARACTER_NUM = 0

AI_4.StayPoints = 
{
	Vec = SVector(3, 0, 0)
}
AI_5.StayPoints = 
{
	Vec = SVector(5, 0, 0)
}
AI_6.StayPoints = 
{
	Vec = SVector(7, 0, 0)
}

-----------------
-- DECISION
----------------

-- 시나리오 생성
-- 안쓰는 캐릭터의 시나리오는 지우고 사용하세요.
tb_Scenario4 = {
				-- TODO:시나리오 추가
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

function AIPeriod(pos)
	return 2
end

function InitStepNum()
	AI_CHARACTER_NUM = AI_CHARACTER_NUM+1
	
	if(In:GetTutoStep() == 1) then	-- 첫번째 스테이지
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 1번부터 설명 시작이며
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
	elseif(In:GetTutoStep() == 6) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 7번부터 설명 시작이며
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
	elseif(In:GetTutoStep() == 11) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 7번부터 설명 시작이며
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
function Character:UpdateExplain(pAgent)
	-- TODO:AI_4 캐릭터가 ExplainStep에서 호출되는 부분
end

-- TryUpdate
function ChangePoint(pAgent, name)
	fTimeDelta = 0;
	name.StayPoints.Vec = SVector(math.random(2,11), 0, math.random(-6,6));
	
	if(In:IsAttachBall(pAgent)==true) and (AI_CHARACTER_NUM ~= 1)then
		randum = math.random(1, 100)
		if(randum < 5) then
			MiniAction:PassOut(pAgent);
		elseif(7.0 < In:GetUseBallElapsedTime()) and (In:GetUseBallElapsedTime() < 12.0) then
			MiniAction:PassOut(pAgent);		
		elseif(23.0 < In:GetUseBallElapsedTime()) and (randum < 40) then
			MiniAction:PassOut(pAgent);		
		end
	end
end

function Character:UpdateTry(pAgent)
	-- TODO:AI_4 캐릭터가 TryStep에서 호출되는 부분
	if(In:GetDistance(pAgent, In:GetAgentByID(1)) > 3.5) then 
	--	ChangePoint(false);
		randnum = math.random(1, 10);
	elseif(In:GetDistance(pAgent, In:GetAgentByID(1)) < 1.5) then -- 거리가 1.5보다 작다면 방향변경
		randnum = math.random(1, 10);
		if(randnum > 9) then
			MiniAction:DriveDribble(pAgent);
		else
			ChangePoint(pAgent, self);
		end
--	elseif(In:GetDistance(pAgent, In:GetAgentByID(1)) < 4.0) then
--		ChangePoint(pAgent);
	elseif(fTimeDelta > 1.5) then -- 일정시간동안 이동했다면 목표지점 변경
		ChangePoint(pAgent, self);
	end
	-- 일단 move
	if(MiniAction:Move(pAgent, self.StayPoints.Vec) == false) then
		ChangePoint(pAgent, self);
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
end

-- 루프 돌고난 후 업데이트
function UpdateEndLoop(dTime)
	-- TODO:루프를 돌고난 후 해야하는 것이 있다면 이곳에 추가해 주세요
end

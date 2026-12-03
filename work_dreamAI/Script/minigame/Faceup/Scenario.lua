--faceup
---------------
-- INCLUDE
---------------

-- 미니게임 공통헤더 포함
--dofile("dreamAI/Script/minigame/Common_Func.lua")
-- 블럭모드 액션파일 포함
--dofile("dreamAI/Script/minigame/Minigame_Action.lua")

-- TODO:기타 포함파일이 있다면 여기에 추가해 주세요.
StayPoints = 
{
	Vec = SVector(5, 0, 0)
}

-- AI 캐릭터가 몇명인지
AI_CHARACTER_NUM = 0

-----------------
-- DECISION
----------------

-- 시나리오 생성
tb_Scenario4 = {
				-- TODO:시나리오 추가
				"Move_4",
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
		nExplainStepLen	= 1	-- 2개의 다이어로그가 있다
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

function ChangePoint(bRandom)
	if(bRandom == false) then
		StayPoints.Vec = In:GetGoalLocation();
	else
		fTimeDelta = 0;
		StayPoints.Vec = SVector(math.random(5,11), 0, math.random(-4,4));
		output("%d %d", StayPoints.Vec:GetX(), StayPoints.Vec:GetZ())
	end
end

-- Update
-- ExplainUpdate
function Character:UpdateExplain(pAgent)
	-- TODO:AI_4 캐릭터가 ExplainStep에서 호출되는 부분
end
randnum = 2;
-- TryUpdate
bDrive = false;
function Character:UpdateTry(pAgent)
	Vec1 = In:GetGoalLocation()-In:GetLocation(pAgent)
	Vec2 = In:GetGoalLocation()-In:GetLocation(In:GetAgentByID(1))
	randnum = math.random(1, 10);
	--if(Vec1:Length() < Vec2:Length()) then
	if(In:GetInterruptCharacter(pAgent) == 0) or (In:GetInterruptCharacter(pAgent) == nil)then	--interruptcharacter가 없으면 무조건 골대로
		output("1 %f %f", In:GetGoalLocation():GetX(), In:GetGoalLocation():GetZ())
		ChangePoint(false);
		if(randnum > 3) and (bDrive == false) then
			MiniAction:DriveDribble(pAgent);
			bDrive = true;
		else
			MiniAction:Move(pAgent, In:GetGoalLocation())
		end
		MiniAction:Move(pAgent, StayPoints.Vec)
	elseif(In:GetState(In:GetAgentByID(1)) == STATE_COLLISION) then	-- collision상태라면 changepoint
		bDrive = false;
		output("2")
		ChangePoint(true);
		if(randnum > 3) and (In:GetState(pAgent) ~= STATE_DRIVEIN) then
			MiniAction:DriveDribble(pAgent);
			ChangePoint(true);
		else
			if(MiniAction:Move(pAgent, StayPoints.Vec, self) == false) then
				ChangePoint(true);
			end
		end
	--[[	ChangePoint(false);
		if(randnum > 2) then
			MiniAction:DriveDribble(pAgent);
		elseif(MiniAction:Move(pAgent, StayPoints.Vec, self) == false) then
			ChangePoint(true);
		end]]--
	elseif(In:GetDistance(pAgent, In:GetAgentByID(1)) < 0.8) then -- 거리가 0.9보다 작다면 방향변경
		output("3")
		ChangePoint(true);
		bDrive = false
		if(MiniAction:Move(pAgent, StayPoints.Vec, self) == false) then
			ChangePoint(true);
		end
	elseif(In:GetDistance(pAgent, In:GetAgentByID(1)) < 1.5) then -- 거리가 1.5보다 작다면 방향변경
		output("4")
		MiniAction:DriveDribble(pAgent);
		MiniAction:Move(pAgent, In:GetGoalLocation())
	elseif(In:GetDistance(pAgent, In:GetAgentByID(1)) > 3.0) then -- 거리가 4.5보다 크다면 골대쪽으로
		output("5")
		ChangePoint(false);
		MiniAction:Move(pAgent, StayPoints.Vec)
	elseif(fTimeDelta > 1.5) then -- 일정시간동안 이동했다면 목표지점 변경
		output("6")
		ChangePoint(true);
		if(MiniAction:Move(pAgent, StayPoints.Vec, self) == false) then
			ChangePoint(true);
		end
	elseif(MiniAction:Move(pAgent, StayPoints.Vec, self) == false) then
		output("move")
		ChangePoint(true);
	end
	-- 일단 move
--[[	if(MiniAction:Move(pAgent, StayPoints.Vec, self) == false) then
		ChangePoint(true);
	end]]--
end

-- ResultUpdate
function Character:UpdateResult(pAgent)
	-- TODO:AI_4 캐릭터가 ResultStep에서 호출되는 부분
--	if(fTimeDelta > 0.2) then
	stop(pAgent);
	bDrive = false;
	Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false)
	if(In:GetBallState() == BALLSTATE_LOSE) then
		MiniAction:CatchBallMove(pAgent)
	end
--	end
end

-- LoopUpdate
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
end

-- 루프 돌고난 후 업데이트
function UpdateEndLoop(dTime)
	-- TODO:루프를 돌고난 후 해야하는 것이 있다면 이곳에 추가해 주세요
end

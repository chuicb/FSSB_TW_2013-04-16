---------------
-- INCLUDE
---------------

-- 미니게임 공통헤더 포함
--dofile("dreamAI/Script/minigame/Common_Func.lua")
-- 공통 액션파일 포함
--dofile("dreamAI/Script/minigame/Minigame_Action.lua")

-- TODO:기타 포함파일이 있다면 여기에 추가해 주세요.

-- AI 캐릭터가 몇명인지
AI_CHARACTER_NUM = 0
DIST_MARKLENGTH_MIN = 0.6

-----------------
-- DECISION
----------------

-- 시나리오 생성
tb_Scenario4 = {
				-- TODO:시나리오 추가
				"MoveMark",
				"Faceup",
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
		nExplainStepLen	= 1	-- 2개의 다이어로그가 있다
		
		maxrand = 100
	elseif(In:GetTutoStep() == 6) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 7번부터 설명 시작이며
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		
		maxrand = 500
	elseif(In:GetTutoStep() == 11) then
		-- Explain하는 부분의 번호
		nExplainStepNum	= In:GetTutoStep()	-- 7번부터 설명 시작이며
		nExplainStepLen	= 1	-- 1개의 다이어로그가 있다
		maxrand = 550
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
function AI_2:UpdateTry(pAgent)
	-- TODO:AI_4 캐릭터가 TryStep에서 호출되는 부분
	if (In:IsAttachBall(pAgent)==true) then
		MiniAction:PassOut(pAgent)
	end
end

bRandUpdate = false

function Character:UpdateTry(pAgent)
	-- TODO:AI_4 캐릭터가 TryStep에서 호출되는 부분
	UserState = In:GetState(In:GetAgentByID(1))
	UserStateType = In:GetStateType(In:GetAgentByID(1))
	
	if(bRandUpdate == true) then
		rand = math.random(1, 1000)
	end
	
	if UserState == STATE_DRIVEIN and (UserStateType == 51 or UserStateType == 54 or UserStateType == 56) and rand < maxrand then
		bRandUpdate = false
		output("r right key down %d", rand)
		if(In:GetDistance(pAgent, In:GetAgentByID(1)) < 3.0) then
			Out:SendKeycode(pAgent, GF_KEYCODE_DIR_9, true)
		else
			stop(pAgent)
		end
	elseif UserState == STATE_DRIVEIN and (UserStateType == 51 or UserStateType == 54 or UserStateType == 56) and rand >= maxrand then
		bRandUpdate = false
		output("r left %d", rand)
		if(In:GetDistance(pAgent, In:GetAgentByID(1)) < 1.0) then
			Out:SendKeycode(pAgent, GF_KEYCODE_DIR_7, true)
		else
			stop(pAgent)
		end
	elseif UserState == STATE_DRIVEIN and (UserStateType == 52 or UserStateType == 53 or UserStateType == 55) and rand < maxrand then
		bRandUpdate = false
		output("l left key down %d", rand)
		--stop(pAgent)
		--Out:SendKeycode(pAgent, GF_KEYCODE_LEFT, true)
		if(In:GetDistance(pAgent, In:GetAgentByID(1)) < 1.0) then
			Out:SendKeycode(pAgent, GF_KEYCODE_DIR_7, true)
		else
			stop(pAgent)
		end
	elseif UserState == STATE_DRIVEIN and (UserStateType == 52 or UserStateType == 53 or UserStateType == 55) and rand >= maxrand then
		bRandUpdate = false
		output("l right %d", rand)
		if(In:GetDistance(pAgent, In:GetAgentByID(1)) < 3.0) then
			Out:SendKeycode(pAgent, GF_KEYCODE_DIR_9, true)
		else
			stop(pAgent)
		end
	elseif (self.iScenario == self.tb_Scenario["MoveMark"]) then
		bRandUpdate = true
		Out:SendKeycode(pAgent, GF_KEYCODE_W, false);
		if(MiniAction:MoveMark(pAgent, 1) == false) and (In:GetBallState() ~= BALLSTATE_LOSE)then
			self:UpdateAction(true, true, self)
		end
	elseif (self.iScenario == self.tb_Scenario["Faceup"]) then
		bRandUpdate = true
		--output("Faceup %f", In:GetDistance(pAgent, In:GetAgentByID(1)));
		MiniAction:FaceUp(pAgent);
		if (MiniAction:MoveMark(pAgent, 1) == true) or (In:IsAttachBall(In:GetAgentByID(1)) == false) then
			Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false);
			self.iScenario = self.tb_Scenario["MoveMark"];
		end
	else -- 아무 시나리오에도 해당하지 않는다면 멈춰라
		bRandUpdate = true
		stop(pAgent);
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
	Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false);
	stop(pAgent);
end

-- 루프 돌고난 후 업데이트
function UpdateEndLoop(dTime)
	-- TODO:루프를 돌고난 후 해야하는 것이 있다면 이곳에 추가해 주세요
end

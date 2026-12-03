---------------
-- INCLUDE
---------------

-- 에이전트 프로파일 포함
--dofile("dreamAI/Script/system_profile.lua")	
-- 기본 AI 숫지
--dofile("dreamAI/Script/system_const.lua")	
-- 기본 AI 함수
--dofile("dreamAI/Script/system_functions.lua")	

In = {}
Out = {}
Adaptor = {}


-- 타이머 초기값은 0
fTimeDelta 		= 0.0
-- 이전 스텝값 저장하는 변수 초기값은 0
nCurrentStepNum		= 0


-- Explain하는 부분의 번호
nExplainStepNum	= 0	-- 설명시작
nExplainStepLen	= 0	-- 설명갯수
-- Try하는 부분의 Step 번호
nTryStepNum		= 0
-- Result를 보여주는부분 Step 번호
nResultStepNum	= 0

-- 캐릭터 클래스, 빈 클래스 생성
Character = { iScenario = 0, bInitial = false, bMove = false, tb_Scenario = {}, nFrameCount = 0 }			

function Character:new(initval)
     initval = initval or {}
     setmetatable(initval, self)
     self.__index = self
     return initval
end
-- 캐릭터 클래스 완성

-- AI 6개 생성 (자신의 캐릭터를 AI로 사용할수도 있다.)
AI_1 = Character:new()
AI_2 = Character:new()
AI_3 = Character:new()
AI_4 = Character:new()
AI_5 = Character:new()
AI_6 = Character:new()

-- AgentProfile 값을 설정해주는 함수. 본래는 ProfileFunc.lua파일에 있지만 호출하지 않으므로 발생하는 Bind 에러를 막기위한 코드
function Pos_AgentProfile_Add(pos, ProfileName)
end
-- 마크할 상대캐릭터 지정해주는 함수. 미니게임모드에서는 마크캐릭을 지정하지 않는다.
function AllocMark()
end

-- AI 이름 요청하면 돌려주는 함수, 추후 멤버변수 접근 쉽도록 하기 위해 작성
function MyName(pAgent)
	if(In:GetIsMyID(pAgent) == 2) then
		return AI_2;
	elseif(In:GetIsMyID(pAgent) == 3) then
		return AI_3;
	elseif(In:GetIsMyID(pAgent) == 4) then
		return AI_4;
	elseif(In:GetIsMyID(pAgent) == 5) then
		return AI_5;
	elseif(In:GetIsMyID(pAgent) == 6) then
		return AI_6;
	end
end

-- 테이블의 이름을 얻어와서 index와 이름을 서로 변환해주는 함수
function TableNumSet(tb_Scenario)
	for index,name in pairs(tb_Scenario) do
		tb_Scenario[name] = index
	end
	return tb_Scenario
end

-- 다음 Action올 넘겨주는 함수 (함수 반환값, 업데이트조건, Scenario를 증가시킬 클래스)
function Character:UpdateAction(bFuncResult, bUpdate, ...)		
	-- 업데이트 해야할 사항이 없을경우
	if arg.n == 0 then
		return
	end
	if(bFuncResult == bUpdate) then
		for index=1,arg.n, 1 do
			arg[index].iScenario = arg[index].iScenario+1;
			if arg[index].iScenario == arg[index].tb_Scenario["End"] then
				arg[index].iScenario = 1;
			end
		end
	end
end

-- 함수 호출되는 부분
function Start(pAgent, dTime)

	UpdateStartLoop(dTime);		-- 루프돌기전 항상 호출
	MyName(pAgent):Init(pAgent); -- 초기화 되는부분 처음 한번만 시도하게됨
	
	if In:GetTutoStep()~=nCurrentStepNum then
		StepChange(pAgent)		-- 스텝이 바뀌었을때 호출
		nCurrentStepNum = In:GetTutoStep();
	end
	if (nCurrentStepNum >= nExplainStepNum) and (nCurrentStepNum < nExplainStepNum+nExplainStepLen) then
		MyName(pAgent):UpdateExplain(pAgent);
	elseif nCurrentStepNum==nTryStepNum then -- 첫번째 씬 시도
		MyName(pAgent):UpdateTry(pAgent);
	elseif nCurrentStepNum==nResultStepNum then -- 첫번째 씬 결과화면 보여주는곳
		MyName(pAgent):UpdateResult(pAgent);
	else
		stop(pAgent);
	end
	
	UpdateEndLoop(dTime); --루프 마지막에 항상 호출
	return false
end

-- 출력창에 출력해주는 함수 편하게 쓰기 위해 작성
function output(str_arg, ...)
	
	local outString
	if arg.n == 0 then
		outString = string.format(str_arg)
	elseif arg.n ==1 then
		outString = string.format(str_arg, arg[1])
	elseif arg.n==2 then
		outString=string.format(str_arg, arg[1], arg[2])
	elseif arg.n==3 then
		outString=string.format(str_arg, arg1[1], arg[2], arg[3])
	end
	Out:DebugStr(outString)
end

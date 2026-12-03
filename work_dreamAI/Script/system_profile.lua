-- 070509 fabien
-- AI 에이전트의 기본 성격 값 
AgentProfile = {
-- 0(normal) ~100 (can not act)
NO_Shoot = 0,
NO_Move = 0,
NO_Stand = 0,
NO_PassOut = 0,
NO_Rebound = 0,
NO_Catch = 0,
NO_Steal = 0,
NO_Block = 0,

-- 0~100 (sensor threshold)
SENS_PROB_CanShoot = 60,			-- StandA 상태에서 슛을 시도하기위한 최소 슛 성공률 
SENS_PROB_GetAutoPassProb = 40,	-- 패스를 시도할 최소한의 성공 확률
SENS_PROB_GetShootProb = 35,		-- MoveA 상태에서 슛을 시도하기위한 최소 슛 성공률
SENS_PROB_CanBlock = 50,			-- 블록을 시도할 최소한의 성공 확률
SENS_PROB_CanSteal = 50,			-- 스틸을 시도할 최소한의 성공 확률		--  bhcho 070510: steal 확률 조절
-- 0~X meters (sensor threshold)
SENS_DIST_RimToShoot = 7.5,		-- 슛을 시도하기위한 X축 최소위치				-- bhcho 070514 조절
SENS_DIST_Rebound = 2.5, 		-- 2.0	-- 리바운드 하기위한 볼과 나의 최대 거리
SENS_X_ReboundBall = 9.5,		--2.0	-- 리바운드 하기위한 볼의 X축 위치
SENS_Y_ReboundBall = 1.7,		--2.0	-- 리바운드 하기위한 볼의 Y축 위치
SENS_Z_ReboundBall = -1,		--2.0	-- 리바운드 하기위한 볼의 Z축 위치

-- -100~100 (sensor error margin)
RAND_PROB_CanShoot = 0,
RAND_PROB_GetAutoPassProb = 0,
RAND_PROB_GetShootProb = 0,
RAND_PROB_CanBlock = 0,
RAND_PROB_CanSteal = 0,
-- +/- X meters (sensor error margin)
RAND_DIST_RimToShoot = 0,
RAND_DIST_Rebound = 0,
RAND_X_ReboundBall = 0,
RAND_Y_ReboundBall = 0,
RAND_Z_ReboundBall = 0,
}


-- 에이전트 프로파일 포함
--dofile("dreamAI/Script/agentprofile.lua")	


function Prob_CanShoot()
	SensValue = AgentProfile["SENS_PROB_CanShoot"] + math.random(-AgentProfile["RAND_PROB_CanShoot"], AgentProfile["RAND_PROB_CanShoot"])
	return SensValue
end
function Prob_GetAutoPassProb() 
	SensValue = AgentProfile["SENS_PROB_GetAutoPassProb"] + math.random(-AgentProfile["RAND_PROB_GetAutoPassProb"], AgentProfile["RAND_PROB_GetAutoPassProb"])
	return SensValue
end
function Prob_GetShootProb() 
	SensValue = AgentProfile["SENS_PROB_GetShootProb"] + math.random(-AgentProfile["RAND_PROB_GetShootProb"], AgentProfile["RAND_PROB_GetShootProb"])
	return SensValue
end
function Prob_CanBlock() 
	SensValue = AgentProfile["SENS_PROB_CanBlock"] + math.random(-AgentProfile["RAND_PROB_CanBlock"], AgentProfile["RAND_PROB_CanBlock"])
	return SensValue
end
function Prob_CanSteal() 
	SensValue = AgentProfile["SENS_PROB_CanSteal"] + math.random(-AgentProfile["RAND_PROB_CanSteal"], AgentProfile["RAND_PROB_CanSteal"])
	return SensValue
end
function Dist_RimToShoot() 
	SensValue = AgentProfile["SENS_DIST_RimToShoot"] + math.random(-AgentProfile["RAND_DIST_RimToShoot"], AgentProfile["RAND_DIST_RimToShoot"])
	return SensValue
end
function Dist_Rebound() 
	SensValue = AgentProfile["SENS_DIST_Rebound"] + math.random(-AgentProfile["RAND_DIST_Rebound"], AgentProfile["RAND_DIST_Rebound"])
	return SensValue
end
function x_ReboundBall() 
	SensValue = AgentProfile["SENS_X_ReboundBall"] + math.random(-AgentProfile["RAND_X_ReboundBall"], AgentProfile["RAND_X_ReboundBall"])
	return SensValue
end
function y_ReboundBall() 
	SensValue = AgentProfile["SENS_Y_ReboundBall"] + math.random(-AgentProfile["RAND_Y_ReboundBall"], AgentProfile["RAND_Y_ReboundBall"])
	return SensValue
end
function z_ReboundBall() 
	SensValue = AgentProfile["SENS_Z_ReboundBall"] + math.random(-AgentProfile["RAND_Z_ReboundBall"], AgentProfile["RAND_Z_ReboundBall"])
	return SensValue
end
function AgentProfile_Add(ProfileName)
	AddProfile = EditProfile_Patterns[ProfileName]
	if AddProfile~=nil then
		for ProfileIndex,ProfileValue in pairs(AgentProfile) do
			for AddIndex, AddValue in pairs(AddProfile) do
				if ProfileIndex == AddIndex and AddValue~=nil then			
					AgentProfile[ProfileIndex] =  AgentProfile[ProfileIndex]  + AddValue
				end
			end
		end
		return true
	else
		return false
	end
end

function AgentProfile_Apply(ProfileName)
	NewProfile = EditProfile_Patterns[ProfileName]
	if NewProfile~=nil then
		for ProfileIndex,ProfileValue in pairs(AgentProfile) do
			for NewIndex, NewValue in pairs(NewProfile) do
				if ProfileIndex == NewIndex and NewValue~=nil then			
					AgentProfile[ProfileIndex] =  NewValue
				end
			end
		end
		return true
	else
		return false
	end
end

function AgentProfile_Reset()
	for ProfileIndex, ProfileValue in pairs(AgentProfile) do
		AgentProfile[ProfileIndex] =  0
	end
end
-- 070509 end
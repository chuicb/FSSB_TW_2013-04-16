pGuardAI.AgentProfile = {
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
SENS_PROB_CanShoot = 25,			-- StandA 상태에서 슛을 시도하기위한 최소 슛 성공률 
SENS_PROB_GetAutoPassProb = 40,	-- 패스를 시도할 최소한의 성공 확률
SENS_PROB_GetShootProb = 35,		-- MoveA 상태에서 슛을 시도하기위한 최소 슛 성공률
SENS_PROB_CanBlock = 30,			-- 블록을 시도할 최소한의 성공 확률
SENS_PROB_CanSteal = 60,			-- 스틸을 시도할 최소한의 성공 확률		--  bhcho 070510: steal 확률 조절
-- 0~X meters (sensor threshold)
SENS_DIST_RimToShoot = 7.5,		-- 슛을 시도하기위한 X축 최소위치				-- bhcho 070514 조절
SENS_DIST_Rebound = 0.6, 		-- 2.0	-- 리바운드 하기위한 볼과 나의 최대 거리
SENS_X_ReboundBall = 9,		--2.0	-- 리바운드 하기위한 볼의 X축 위치
SENS_Y_ReboundBall = 2.5,		--2.0	-- 리바운드 하기위한 볼의 Y축 위치
SENS_Z_ReboundBall = -1,		--2.0	-- 리바운드 하기위한 볼의 Z축 위치

-- bhcho 070709 start
SENS_DIST_Mark = 0.5,
SENS_DIST_MaxMark = 0.6,
SENS_DIST_MinMove = 0.4,
SENS_DIST_Block = 2.0,
SENS_DIST_Steal = 1.0,
SENS_DIST_FaceUp = 0.8,
SENS_DIST_MinShoot = 4.0,
SENS_DIST_MaxShoot = 7.5,
SENS_DIST_ChangeMark = 1.0,
-- bhcho 070709 end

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

-- bhcho 070709 start
RAND_DIST_Mark = 0,
RAND_DIST_MaxMark = 0,
RAND_DIST_MinMove = 0,
RAND_DIST_Block = 0,
RAND_DIST_Steal = 0,
RAND_DIST_FaceUp = 0,
RAND_DIST_MinShoot = 0,
RAND_DIST_MaxShoot = 0,
RAND_DIST_ChangeMark = 0
-- bhcho 070709 end

}

pForwardAI.AgentProfile = {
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
SENS_PROB_CanShoot = 25,			-- StandA 상태에서 슛을 시도하기위한 최소 슛 성공률 
SENS_PROB_GetAutoPassProb = 40,	-- 패스를 시도할 최소한의 성공 확률
SENS_PROB_GetShootProb = 35,		-- MoveA 상태에서 슛을 시도하기위한 최소 슛 성공률
SENS_PROB_CanBlock = 30,			-- 블록을 시도할 최소한의 성공 확률
SENS_PROB_CanSteal = 50,			-- 스틸을 시도할 최소한의 성공 확률		--  bhcho 070510: steal 확률 조절
-- 0~X meters (sensor threshold)
SENS_DIST_RimToShoot = 7.5,		-- 슛을 시도하기위한 X축 최소위치				-- bhcho 070514 조절
SENS_DIST_Rebound = 0.6, 		-- 2.0	-- 리바운드 하기위한 볼과 나의 최대 거리
SENS_X_ReboundBall = 9,		--2.0	-- 리바운드 하기위한 볼의 X축 위치
SENS_Y_ReboundBall = 2.5,		--2.0	-- 리바운드 하기위한 볼의 Y축 위치
SENS_Z_ReboundBall = -1,		--2.0	-- 리바운드 하기위한 볼의 Z축 위치

-- bhcho 070709 start
SENS_DIST_Mark = 0.5,
SENS_DIST_MaxMark = 0.6,
SENS_DIST_MinMove = 0.4,
SENS_DIST_Block = 2.0,
SENS_DIST_Steal = 1.0,
SENS_DIST_FaceUp = 0.8,
SENS_DIST_MinShoot = 3.0,
SENS_DIST_MaxShoot = 7.0,
SENS_DIST_ChangeMark = 1.0,
-- bhcho 070709 end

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

-- bhcho 070709 start
RAND_DIST_Mark = 0,
RAND_DIST_MaxMark = 0,
RAND_DIST_MinMove = 0,
RAND_DIST_Block = 0,
RAND_DIST_Steal = 0,
RAND_DIST_FaceUp = 0,
RAND_DIST_MinShoot = 0,
RAND_DIST_MaxShoot = 0,
RAND_DIST_ChangeMark = 0
-- bhcho 070709 end

}

pCenterAI.AgentProfile = {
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
SENS_PROB_CanShoot = 40,			-- StandA 상태에서 슛을 시도하기위한 최소 슛 성공률 
SENS_PROB_GetAutoPassProb = 40,	-- 패스를 시도할 최소한의 성공 확률
SENS_PROB_GetShootProb = 35,		-- MoveA 상태에서 슛을 시도하기위한 최소 슛 성공률
SENS_PROB_CanBlock = 30,			-- 블록을 시도할 최소한의 성공 확률
SENS_PROB_CanSteal = 50,			-- 스틸을 시도할 최소한의 성공 확률		--  bhcho 070510: steal 확률 조절
-- 0~X meters (sensor threshold)
SENS_DIST_RimToShoot = 7.5,		-- 슛을 시도하기위한 X축 최소위치				-- bhcho 070514 조절
SENS_DIST_Rebound = 0.6, 		-- 2.0	-- 리바운드 하기위한 볼과 나의 최대 거리
SENS_X_ReboundBall = 9,		--2.0	-- 리바운드 하기위한 볼의 X축 위치
SENS_Y_ReboundBall = 2.5,		--2.0	-- 리바운드 하기위한 볼의 Y축 위치
SENS_Z_ReboundBall = -1,		--2.0	-- 리바운드 하기위한 볼의 Z축 위치

-- bhcho 070709 start
SENS_DIST_Mark = 0.5,
SENS_DIST_MaxMark = 0.6,
SENS_DIST_MinMove = 0.4,
SENS_DIST_Block = 2.0,
SENS_DIST_Steal = 1.0,
SENS_DIST_FaceUp = 0.8,
SENS_DIST_MinShoot = 0,
SENS_DIST_MaxShoot = 3.0,
SENS_DIST_ChangeMark = 1.0,
-- bhcho 070709 end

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

-- bhcho 070709 start
RAND_DIST_Mark = 0,
RAND_DIST_MaxMark = 0,
RAND_DIST_MinMove = 0,
RAND_DIST_Block = 0,
RAND_DIST_Steal = 0,
RAND_DIST_FaceUp = 0,
RAND_DIST_MinShoot = 0,
RAND_DIST_MaxShoot = 0,
RAND_DIST_ChangeMark = 0
-- bhcho 070709 end

}
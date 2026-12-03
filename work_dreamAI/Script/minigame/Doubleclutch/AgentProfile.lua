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
SENS_PROB_MinCanShoot = 25,     -- StandA 상태에서 슛을 시도하기위한 최소 슛 성공률 
SENS_PROB_MaxCanShoot = 100,			
SENS_PROB_MinGetAutoPassProb = 40,	-- 패스를 시도할 최소한의 성공 확률
SENS_PROB_MaxGetAutoPassProb = 100,
SENS_PROB_MinGetShootProb = 35,		-- MoveA 상태에서 슛을 시도하기위한 최소 슛 성공률
SENS_PROB_MaxGetShootProb = 100,
SENS_PROB_MinCanBlock = 20,			-- 블록을 시도할 최소한의 성공 확률
SENS_PROB_MaxCanBlock = 100,
SENS_PROB_MinCanSteal = 0,			-- 스틸을 시도할 최소한의 성공 확률		--  bhcho 070510: steal 확률 조절
SENS_PROB_MaxCanSteal = 100,
-- 0~X meters (sensor threshold)
SENS_DIST_RimToShoot = 7.5,		-- 슛을 시도하기위한 X축 최소위치				-- bhcho 070514 조절
SENS_DIST_MinRebound = 0.0, 		
SENS_DIST_MaxRebound = 0.6,			-- 2.0	-- 리바운드 하기위한 볼과 나의 최대 거리
SENS_X_ReboundBall = 9,		--2.0	-- 리바운드 하기위한 볼의 X축 위치
SENS_Y_MinReboundBall = 2.5,		--2.0	-- 리바운드 하기위한 볼의 Y축 위치
SENS_Y_MaxReboundBall = 3.7,
SENS_Z_ReboundBall = -1,		--2.0	-- 리바운드 하기위한 볼의 Z축 위치

-- bhcho 070709 start
SENS_DIST_Mark = 1.0,
SENS_DIST_MaxMark = 0.6,
SENS_DIST_MinMove = 0.4,
SENS_DIST_MinBlock = 0.0,
SENS_DIST_MaxBlock = 2.0,
SENS_DIST_MinSteal = 0,
SENS_DIST_MaxSteal = 1.3,
SENS_DIST_MinFaceUp = 0.0,
SENS_DIST_MaxFaceUp = 1.3,
SENS_DIST_MinShoot = 4.0,
SENS_DIST_MaxShoot = 7.0,
SENS_DIST_ChangeMark = 1.5,
-- bhcho 070709 end

-- -100~100 (sensor error margin)
RAND_PROB_MinCanShoot = 0,
RAND_PROB_MaxCanShoot = 0,
RAND_PROB_MinGetAutoPassProb = 0,
RAND_PROB_MaxGetAutoPassProb = 0,
RAND_PROB_MinGetShootProb = 0,
RAND_PROB_MaxGetShootProb = 0,
RAND_PROB_MinCanBlock = 0,
RAND_PROB_MaxCanBlock = 0,
RAND_PROB_MinCanSteal = 0,
RAND_PROB_MaxCanSteal = 0,
-- +/- X meters (sensor error margin)
RAND_DIST_RimToShoot = 0,
RAND_DIST_MinRebound = 0,
RAND_DIST_MaxRebound = 0,
RAND_X_ReboundBall = 0,
RAND_Y_MinReboundBall = 0,
RAND_Y_MaxReboundBall = 0,
RAND_Z_ReboundBall = 0,

-- bhcho 070709 start
RAND_DIST_Mark = 0,
RAND_DIST_MaxMark = 0,
RAND_DIST_MinMove = 0,
RAND_DIST_MinBlock = 0,
RAND_DIST_MaxBlock = 0,
RAND_DIST_MinSteal = 0,
RAND_DIST_MaxSteal = 0,
RAND_DIST_MinFaceUp = 0,
RAND_DIST_MaxFaceUp = 0,
RAND_DIST_MinShoot = 0,
RAND_DIST_MaxShoot = 0,
RAND_DIST_ChangeMark = 0,
-- bhcho 070709 end

AI_Period = 2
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
SENS_PROB_MinCanShoot = 25,     -- StandA 상태에서 슛을 시도하기위한 최소 슛 성공률 
SENS_PROB_MaxCanShoot = 100,
SENS_PROB_MinGetAutoPassProb = 40,	-- 패스를 시도할 최소한의 성공 확률
SENS_PROB_MaxGetAutoPassProb = 100,
SENS_PROB_MinGetShootProb = 35,		-- MoveA 상태에서 슛을 시도하기위한 최소 슛 성공률
SENS_PROB_MaxGetShootProb = 100,
SENS_PROB_MinCanBlock = 20,			-- 블록을 시도할 최소한의 성공 확률
SENS_PROB_MaxCanBlock = 100,
SENS_PROB_MinCanSteal = 0,			-- 스틸을 시도할 최소한의 성공 확률		--  bhcho 070510: steal 확률 조절
SENS_PROB_MaxCanSteal = 100,
-- 0~X meters (sensor threshold)
SENS_DIST_RimToShoot = 7.5,		-- 슛을 시도하기위한 X축 최소위치				-- bhcho 070514 조절
SENS_DIST_MinRebound = 0.0, 		
SENS_DIST_MaxRebound = 0.6,			-- 2.0	-- 리바운드 하기위한 볼과 나의 최대 거리
SENS_X_ReboundBall = 9,		--2.0	-- 리바운드 하기위한 볼의 X축 위치
SENS_Y_MinReboundBall = 2.5,		--2.0	-- 리바운드 하기위한 볼의 Y축 위치
SENS_Y_MaxReboundBall = 3.7,
SENS_Z_ReboundBall = -1,		--2.0	-- 리바운드 하기위한 볼의 Z축 위치

-- bhcho 070709 start
SENS_DIST_Mark = 1.0,
SENS_DIST_MaxMark = 0.6,
SENS_DIST_MinMove = 0.4,
SENS_DIST_MinBlock = 0.0,
SENS_DIST_MaxBlock = 2.0,
SENS_DIST_MinSteal = 0,
SENS_DIST_MaxSteal = 1.3,
SENS_DIST_MinFaceUp = 0.0,
SENS_DIST_MaxFaceUp = 1.3,
SENS_DIST_MinShoot = 3.0,
SENS_DIST_MaxShoot = 7.0,
SENS_DIST_ChangeMark = 1.5,
-- bhcho 070709 end

-- -100~100 (sensor error margin)
RAND_PROB_MinCanShoot = 0,
RAND_PROB_MaxCanShoot = 0,
RAND_PROB_MinGetAutoPassProb = 0,
RAND_PROB_MaxGetAutoPassProb = 0,
RAND_PROB_MinGetShootProb = 0,
RAND_PROB_MaxGetShootProb = 0,
RAND_PROB_MinCanBlock = 0,
RAND_PROB_MaxCanBlock = 0,
RAND_PROB_MinCanSteal = 0,
RAND_PROB_MaxCanSteal = 0,
-- +/- X meters (sensor error margin)
RAND_DIST_RimToShoot = 0,
RAND_DIST_MinRebound = 0,
RAND_DIST_MaxRebound = 0,
RAND_X_ReboundBall = 0,
RAND_Y_MinReboundBall = 0,
RAND_Y_MaxReboundBall = 0,
RAND_Z_ReboundBall = 0,

-- bhcho 070709 start
RAND_DIST_Mark = 0,
RAND_DIST_MaxMark = 0,
RAND_DIST_MinMove = 0,
RAND_DIST_MinBlock = 0,
RAND_DIST_MaxBlock = 0,
RAND_DIST_MinSteal = 0,
RAND_DIST_MaxSteal = 0,
RAND_DIST_MinFaceUp = 0,
RAND_DIST_MaxFaceUp = 0,
RAND_DIST_MinShoot = 0,
RAND_DIST_MaxShoot = 0,
RAND_DIST_ChangeMark = 0,
-- bhcho 070709 end

AI_Period = 2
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
SENS_PROB_MinCanShoot = 40,     -- StandA 상태에서 슛을 시도하기위한 최소 슛 성공률 
SENS_PROB_MaxCanShoot = 100,
SENS_PROB_MinGetAutoPassProb = 40,	-- 패스를 시도할 최소한의 성공 확률
SENS_PROB_MaxGetAutoPassProb = 100,
SENS_PROB_MinGetShootProb = 35,		-- MoveA 상태에서 슛을 시도하기위한 최소 슛 성공률
SENS_PROB_MaxGetShootProb = 100,
SENS_PROB_MinCanBlock = 20,			-- 블록을 시도할 최소한의 성공 확률
SENS_PROB_MaxCanBlock = 100,
SENS_PROB_MinCanSteal = 0,			-- 스틸을 시도할 최소한의 성공 확률		--  bhcho 070510: steal 확률 조절
SENS_PROB_MaxCanSteal = 100,			-- 스틸을 시도할 최소한의 성공 확률		--  bhcho 070510: steal 확률 조절
-- 0~X meters (sensor threshold)
SENS_DIST_RimToShoot = 7.5,		-- 슛을 시도하기위한 X축 최소위치				-- bhcho 070514 조절
SENS_DIST_MinRebound = 0.0, 		
SENS_DIST_MaxRebound = 0.6,			-- 2.0	-- 리바운드 하기위한 볼과 나의 최대 거리
SENS_X_ReboundBall = 9,		--2.0	-- 리바운드 하기위한 볼의 X축 위치
SENS_Y_MinReboundBall = 2.5,		--2.0	-- 리바운드 하기위한 볼의 Y축 위치
SENS_Y_MaxReboundBall = 3.8,
SENS_Z_ReboundBall = -1,		--2.0	-- 리바운드 하기위한 볼의 Z축 위치

-- bhcho 070709 start
SENS_DIST_Mark = 1.0,
SENS_DIST_MaxMark = 0.6,
SENS_DIST_MinMove = 0.4,
SENS_DIST_MinBlock = 0.0,
SENS_DIST_MaxBlock = 2.0,
SENS_DIST_MinSteal = 0,
SENS_DIST_MaxSteal = 1.2,
SENS_DIST_MinFaceUp = 0.0,
SENS_DIST_MaxFaceUp = 1.3,
SENS_DIST_MinShoot = 0,
SENS_DIST_MaxShoot = 3.0,
SENS_DIST_ChangeMark = 1.5,
-- bhcho 070709 end

-- -100~100 (sensor error margin)
RAND_PROB_MinCanShoot = 0,
RAND_PROB_MaxCanShoot = 0,
RAND_PROB_MinGetAutoPassProb = 0,
RAND_PROB_MaxGetAutoPassProb = 0,
RAND_PROB_MinGetShootProb = 0,
RAND_PROB_MaxGetShootProb = 0,
RAND_PROB_MinCanBlock = 0,
RAND_PROB_MaxCanBlock = 0,
RAND_PROB_MinCanSteal = 0,
RAND_PROB_MaxCanSteal = 0,
-- +/- X meters (sensor error margin)
RAND_DIST_RimToShoot = 0,
RAND_DIST_MinRebound = 0,
RAND_DIST_MaxRebound = 0,
RAND_X_ReboundBall = 0,
RAND_Y_MinReboundBall = 0,
RAND_Y_MaxReboundBall = 0,
RAND_Z_ReboundBall = 0,

-- bhcho 070709 start
RAND_DIST_Mark = 0,
RAND_DIST_MaxMark = 0,
RAND_DIST_MinMove = 0,
RAND_DIST_MinBlock = 0,
RAND_DIST_MaxBlock = 0,
RAND_DIST_MinSteal = 0,
RAND_DIST_MaxSteal = 0,
RAND_DIST_MinFaceUp = 0,
RAND_DIST_MaxFaceUp = 0,
RAND_DIST_MinShoot = 0,
RAND_DIST_MaxShoot = 0,
RAND_DIST_ChangeMark = 0,
-- bhcho 070709 end

AI_Period = 2
}
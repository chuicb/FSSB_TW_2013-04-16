pForwardAI.EditProfile_Patterns = {
Easy = {
	-- 0(normal) ~100 (can not act)
	NO_Shoot = 0,
	NO_Move = 0,
	NO_Stand = 0,
	NO_PassOut = 0,
	NO_Rebound = 0,
	NO_Catch = 0,
	NO_Steal = 0,
	NO_Block = 0,
	
	-- -100~100 (sensor threshold modifier)
	SENS_PROB_MinCanShoot = 0, -- 5, bhcho 070613 ½¸ ¸øÇÏ°Ô
	SENS_PROB_MaxCanShoot = 0, -- 5, bhcho 070613 ½¸ ¸øÇÏ°Ô
	SENS_PROB_MinGetAutoPassProb = 20,
	SENS_PROB_MaxGetAutoPassProb = 20,
	SENS_PROB_MinGetShootProb = 5,
	SENS_PROB_MaxGetShootProb = 5,
	SENS_PROB_MinCanBlock = -20,
	SENS_PROB_MaxCanBlock = -20,
	SENS_PROB_MinCanSteal = -5, -- bhcho 070614 ½ºÆ¿ È®·ü Á¶Àý
	SENS_PROB_MaxCanSteal = -5, -- bhcho 070614 ½ºÆ¿ È®·ü Á¶Àý
	-- +/- X meters (sensor threshold modifier)
	SENS_DIST_RimToShoot = 0,
	SENS_DIST_MinRebound = 0,
	SENS_DIST_MaxRebound = 0,
	SENS_X_ReboundBall = 0,
	SENS_Y_MinReboundBall = 0,
	SENS_Y_MaxReboundBall = 0,
	SENS_Z_ReboundBall = 0,

	-- bhcho 070709 start
	SENS_DIST_Mark = 0,
	SENS_DIST_MaxMark = 0,
	SENS_DIST_MinMove = 0,
	SENS_DIST_MinBlock = 0,
	SENS_DIST_MaxBlock = 0,
	SENS_DIST_MinSteal = 0,
	SENS_DIST_MaxSteal = 0,
	SENS_DIST_MinFaceUp = 0,
	SENS_DIST_MaxFaceUp = 0,
	SENS_DIST_MinShoot = 0,
	SENS_DIST_MaxShoot = 0,
	SENS_DIST_ChangeMark = 0,
	-- bhcho 070709 end

	-- -100~100 (sensor error margin)
	RAND_PROB_MinCanShoot = 10,
	RAND_PROB_MaxCanShoot = 10,
	RAND_PROB_MinGetAutoPassProb = 10,
	RAND_PROB_MaxGetAutoPassProb = 10,
	RAND_PROB_MinGetShootProb = 10,
	RAND_PROB_MaxGetShootProb = 10,
	RAND_PROB_MinCanBlock = 10,
	RAND_PROB_MaxCanBlock = 10,
	RAND_PROB_MinCanSteal = 10,
	RAND_PROB_MaxCanSteal = 10,
	-- +/- X meters (sensor error margin)
	RAND_DIST_RimToShoot = 3,
	RAND_DIST_MinRebound = 1,
	RAND_DIST_MaxRebound = 1,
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
	},
Normal = {
	-- 0(normal) ~100 (can not act)
	NO_Shoot = 0,
	NO_Move = 0,
	NO_Stand = 0,
	NO_PassOut = 0,
	NO_Rebound = 0,
	NO_Catch = 0,
	NO_Steal = 0,
	NO_Block = 0,
	
	-- -100~100 (sensor threshold modifier)
	SENS_PROB_MinCanShoot = 0, -- 5, bhcho 070613 ½¸ ¸øÇÏ°Ô
	SENS_PROB_MaxCanShoot = 0, -- 5, bhcho 070613 ½¸ ¸øÇÏ°Ô
	SENS_PROB_MinGetAutoPassProb = 20,
	SENS_PROB_MaxGetAutoPassProb = 20,
	SENS_PROB_MinGetShootProb = 5,
	SENS_PROB_MaxGetShootProb = 5,
	SENS_PROB_MinCanBlock = -20,
	SENS_PROB_MaxCanBlock = -20,
	SENS_PROB_MinCanSteal = -5, -- bhcho 070614 ½ºÆ¿ È®·ü Á¶Àý
	SENS_PROB_MaxCanSteal = -5, -- bhcho 070614 ½ºÆ¿ È®·ü Á¶Àý
	-- +/- X meters (sensor threshold modifier)
	SENS_DIST_RimToShoot = 0,
	SENS_DIST_MinRebound = 0,
	SENS_DIST_MaxRebound = 0,
	SENS_X_ReboundBall = 0,
	SENS_Y_MinReboundBall = 0,
	SENS_Y_MaxReboundBall = 0,
	SENS_Z_ReboundBall = 0,

	-- bhcho 070709 start
	SENS_DIST_Mark = 0,
	SENS_DIST_MaxMark = 0,
	SENS_DIST_MinMove = 0,
	SENS_DIST_MinBlock = 0,
	SENS_DIST_MaxBlock = 0,
	SENS_DIST_MinSteal = 0,
	SENS_DIST_MaxSteal = 0,
	SENS_DIST_MinFaceUp = 0,
	SENS_DIST_MaxFaceUp = 0,
	SENS_DIST_MinShoot = 0,
	SENS_DIST_MaxShoot = 0,
	SENS_DIST_ChangeMark = 0,
	-- bhcho 070709 end

	-- -100~100 (sensor error margin)
	RAND_PROB_MinCanShoot = 10,
	RAND_PROB_MaxCanShoot = 10,
	RAND_PROB_MinGetAutoPassProb = 10,
	RAND_PROB_MaxGetAutoPassProb = 10,
	RAND_PROB_MinGetShootProb = 10,
	RAND_PROB_MaxGetShootProb = 10,
	RAND_PROB_MinCanBlock = 10,
	RAND_PROB_MaxCanBlock = 10,
	RAND_PROB_MinCanSteal = 10,
	RAND_PROB_MaxCanSteal = 10,
	-- +/- X meters (sensor error margin)
	RAND_DIST_RimToShoot = 3,
	RAND_DIST_MinRebound = 1,
	RAND_DIST_MaxRebound = 1,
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
	
	AI_Period = 1
	},
Hard = {
	-- 0(normal) ~100 (can not act)
	NO_Shoot = 0,
	NO_Move = 0,
	NO_Stand = 0,
	NO_PassOut = 0,
	NO_Rebound = 0,
	NO_Catch = 0,
	NO_Steal = 0,
	NO_Block = 0,
	
	-- -100~100 (sensor threshold modifier)
	SENS_PROB_MinCanShoot = 0, -- 5, bhcho 070613 ½¸ ¸øÇÏ°Ô
	SENS_PROB_MaxCanShoot = 0, -- 5, bhcho 070613 ½¸ ¸øÇÏ°Ô
	SENS_PROB_MinGetAutoPassProb = 20,
	SENS_PROB_MaxGetAutoPassProb = 20,
	SENS_PROB_MinGetShootProb = 5,
	SENS_PROB_MaxGetShootProb = 5,
	SENS_PROB_MinCanBlock = -20,
	SENS_PROB_MaxCanBlock = -20,
	SENS_PROB_MinCanSteal = -5, -- bhcho 070614 ½ºÆ¿ È®·ü Á¶Àý
	SENS_PROB_MaxCanSteal = -5, -- bhcho 070614 ½ºÆ¿ È®·ü Á¶Àý
	-- +/- X meters (sensor threshold modifier)
	SENS_DIST_RimToShoot = 0,
	SENS_DIST_MinRebound = 0,
	SENS_DIST_MaxRebound = 0,
	SENS_X_ReboundBall = 0,
	SENS_Y_MinReboundBall = 0,
	SENS_Y_MaxReboundBall = 0,
	SENS_Z_ReboundBall = 0,

	-- bhcho 070709 start
	SENS_DIST_Mark = 0,
	SENS_DIST_MaxMark = 0,
	SENS_DIST_MinMove = 0,
	SENS_DIST_MinBlock = 0,
	SENS_DIST_MaxBlock = 0,
	SENS_DIST_MinSteal = 0,
	SENS_DIST_MaxSteal = 0,
	SENS_DIST_MinFaceUp = 0,
	SENS_DIST_MaxFaceUp = 0,
	SENS_DIST_MinShoot = 0,
	SENS_DIST_MaxShoot = 0,
	SENS_DIST_ChangeMark = 0,
	-- bhcho 070709 end

	-- -100~100 (sensor error margin)
	RAND_PROB_MinCanShoot = 10,
	RAND_PROB_MaxCanShoot = 10,
	RAND_PROB_MinGetAutoPassProb = 10,
	RAND_PROB_MaxGetAutoPassProb = 10,
	RAND_PROB_MinGetShootProb = 10,
	RAND_PROB_MaxGetShootProb = 10,
	RAND_PROB_MinCanBlock = 10,
	RAND_PROB_MaxCanBlock = 10,
	RAND_PROB_MinCanSteal = 10,
	RAND_PROB_MaxCanSteal = 10,
	-- +/- X meters (sensor error margin)
	RAND_DIST_RimToShoot = 3,
	RAND_DIST_MinRebound = 1,
	RAND_DIST_MaxRebound = 1,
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
	
	AI_Period = 0
	}

}
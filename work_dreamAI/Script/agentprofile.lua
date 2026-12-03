EditProfile_Patterns = {
Average = {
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
	SENS_PROB_CanShoot = 15, -- 5, bhcho 070613 ½¸ ¸øÇÏ°Ô
	SENS_PROB_GetAutoPassProb = 20,
	SENS_PROB_GetShootProb = 5,
	SENS_PROB_CanBlock = -20,
	SENS_PROB_CanSteal = -5, -- bhcho 070614 ½ºÆ¿ È®·ü Á¶Àý
	-- +/- X meters (sensor threshold modifier)
	SENS_DIST_RimToShoot = 0,
	SENS_DIST_Rebound = 0,
	SENS_X_ReboundBall = 0,
	SENS_Y_ReboundBall = 0,
	SENS_Z_ReboundBall = 0,

	-- -100~100 (sensor error margin)
	RAND_PROB_CanShoot = 10,
	RAND_PROB_GetAutoPassProb = 10,
	RAND_PROB_GetShootProb = 10,
	RAND_PROB_CanBlock = 10,
	RAND_PROB_CanSteal = 10,
	-- +/- X meters (sensor error margin)
	RAND_DIST_RimToShoot = 3,
	RAND_DIST_Rebound = 1,
	RAND_X_ReboundBall = 0,
	RAND_Y_ReboundBall = 0,
	RAND_Z_ReboundBall = 0,
	}

}
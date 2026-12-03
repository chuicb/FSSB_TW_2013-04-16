function Pos_Prob_MinCanShoot(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_PROB_MinCanShoot"] + math.random(-pCenterAI.AgentProfile["RAND_PROB_MinCanShoot"], pCenterAI.AgentProfile["RAND_PROB_MinCanShoot"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_PROB_MinCanShoot"] + math.random(-pForwardAI.AgentProfile["RAND_PROB_MinCanShoot"], pForwardAI.AgentProfile["RAND_PROB_MinCanShoot"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_PROB_MinCanShoot"] + math.random(-pGuardAI.AgentProfile["RAND_PROB_MinCanShoot"], pGuardAI.AgentProfile["RAND_PROB_MinCanShoot"])
	end
	return SensValue
end

function Pos_Prob_MaxCanShoot(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_PROB_MaxCanShoot"] + math.random(-pCenterAI.AgentProfile["RAND_PROB_MaxCanShoot"], pCenterAI.AgentProfile["RAND_PROB_MaxCanShoot"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_PROB_MaxCanShoot"] + math.random(-pForwardAI.AgentProfile["RAND_PROB_MaxCanShoot"], pForwardAI.AgentProfile["RAND_PROB_MaxCanShoot"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_PROB_MaxCanShoot"] + math.random(-pGuardAI.AgentProfile["RAND_PROB_MaxCanShoot"], pGuardAI.AgentProfile["RAND_PROB_MaxCanShoot"])
	end
	return SensValue
end

function Pos_Prob_MinGetAutoPassProb(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_PROB_MinGetAutoPassProb"] + math.random(-pCenterAI.AgentProfile["RAND_PROB_MinGetAutoPassProb"], pCenterAI.AgentProfile["RAND_PROB_MinGetAutoPassProb"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_PROB_MinGetAutoPassProb"] + math.random(-pForwardAI.AgentProfile["RAND_PROB_MinGetAutoPassProb"], pForwardAI.AgentProfile["RAND_PROB_MinGetAutoPassProb"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_PROB_MinGetAutoPassProb"] + math.random(-pGuardAI.AgentProfile["RAND_PROB_MinGetAutoPassProb"], pGuardAI.AgentProfile["RAND_PROB_MinGetAutoPassProb"])
	end
	return SensValue
end

function Pos_Prob_MaxGetAutoPassProb(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_PROB_MaxGetAutoPassProb"] + math.random(-pCenterAI.AgentProfile["RAND_PROB_MaxGetAutoPassProb"], pCenterAI.AgentProfile["RAND_PROB_MaxGetAutoPassProb"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_PROB_MaxGetAutoPassProb"] + math.random(-pForwardAI.AgentProfile["RAND_PROB_MaxGetAutoPassProb"], pForwardAI.AgentProfile["RAND_PROB_MaxGetAutoPassProb"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_PROB_MaxGetAutoPassProb"] + math.random(-pGuardAI.AgentProfile["RAND_PROB_MaxGetAutoPassProb"], pGuardAI.AgentProfile["RAND_PROB_MaxGetAutoPassProb"])
	end
	return SensValue
end

function Pos_Prob_MinGetShootProb(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_PROB_MinGetShootProb"] + math.random(-pCenterAI.AgentProfile["RAND_PROB_MinGetShootProb"], pCenterAI.AgentProfile["RAND_PROB_MinGetShootProb"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_PROB_MinGetShootProb"] + math.random(-pForwardAI.AgentProfile["RAND_PROB_MinGetShootProb"], pForwardAI.AgentProfile["RAND_PROB_MinGetShootProb"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_PROB_MinGetShootProb"] + math.random(-pGuardAI.AgentProfile["RAND_PROB_MinGetShootProb"], pGuardAI.AgentProfile["RAND_PROB_MinGetShootProb"])
	end
	return SensValue
end

function Pos_Prob_MaxGetShootProb(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_PROB_MaxGetShootProb"] + math.random(-pCenterAI.AgentProfile["RAND_PROB_MaxGetShootProb"], pCenterAI.AgentProfile["RAND_PROB_MaxGetShootProb"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_PROB_MaxGetShootProb"] + math.random(-pForwardAI.AgentProfile["RAND_PROB_MaxGetShootProb"], pForwardAI.AgentProfile["RAND_PROB_MaxGetShootProb"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_PROB_MaxGetShootProb"] + math.random(-pGuardAI.AgentProfile["RAND_PROB_MaxGetShootProb"], pGuardAI.AgentProfile["RAND_PROB_MaxGetShootProb"])
	end
	return SensValue
end


function Pos_Prob_MinCanBlock(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_PROB_MinCanBlock"] + math.random(-pCenterAI.AgentProfile["RAND_PROB_MinCanBlock"], pCenterAI.AgentProfile["RAND_PROB_MinCanBlock"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_PROB_MinCanBlock"] + math.random(-pForwardAI.AgentProfile["RAND_PROB_MinCanBlock"], pForwardAI.AgentProfile["RAND_PROB_MinCanBlock"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_PROB_MinCanBlock"] + math.random(-pGuardAI.AgentProfile["RAND_PROB_MinCanBlock"], pGuardAI.AgentProfile["RAND_PROB_MinCanBlock"])
	end
	return SensValue
end

function Pos_Prob_MaxCanBlock(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_PROB_MaxCanBlock"] + math.random(-pCenterAI.AgentProfile["RAND_PROB_MaxCanBlock"], pCenterAI.AgentProfile["RAND_PROB_MaxCanBlock"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_PROB_MaxCanBlock"] + math.random(-pForwardAI.AgentProfile["RAND_PROB_MaxCanBlock"], pForwardAI.AgentProfile["RAND_PROB_MaxCanBlock"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_PROB_MaxCanBlock"] + math.random(-pGuardAI.AgentProfile["RAND_PROB_MaxCanBlock"], pGuardAI.AgentProfile["RAND_PROB_MaxCanBlock"])
	end
	return SensValue
end


function Pos_Prob_MinCanSteal(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_PROB_MinCanSteal"] + math.random(-pCenterAI.AgentProfile["RAND_PROB_MinCanSteal"], pCenterAI.AgentProfile["RAND_PROB_MinCanSteal"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_PROB_MinCanSteal"] + math.random(-pForwardAI.AgentProfile["RAND_PROB_MinCanSteal"], pForwardAI.AgentProfile["RAND_PROB_MinCanSteal"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_PROB_MinCanSteal"] + math.random(-pGuardAI.AgentProfile["RAND_PROB_MinCanSteal"], pGuardAI.AgentProfile["RAND_PROB_MinCanSteal"])
	end
	return SensValue
end

function Pos_Prob_MaxCanSteal(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_PROB_MaxCanSteal"] + math.random(-pCenterAI.AgentProfile["RAND_PROB_MaxCanSteal"], pCenterAI.AgentProfile["RAND_PROB_MaxCanSteal"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_PROB_MaxCanSteal"] + math.random(-pForwardAI.AgentProfile["RAND_PROB_MaxCanSteal"], pForwardAI.AgentProfile["RAND_PROB_MaxCanSteal"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_PROB_MaxCanSteal"] + math.random(-pGuardAI.AgentProfile["RAND_PROB_MaxCanSteal"], pGuardAI.AgentProfile["RAND_PROB_MaxCanSteal"])
	end
	return SensValue
end


function Pos_Dist_RimToShoot(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_RimToShoot"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_RimToShoot"], pCenterAI.AgentProfile["RAND_DIST_RimToShoot"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_RimToShoot"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_RimToShoot"], pForwardAI.AgentProfile["RAND_DIST_RimToShoot"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_RimToShoot"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_RimToShoot"], pGuardAI.AgentProfile["RAND_DIST_RimToShoot"])
	end
	return SensValue
end

function Pos_Dist_MinRebound(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_MinRebound"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_MinRebound"], pCenterAI.AgentProfile["RAND_DIST_MinRebound"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_MinRebound"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_MinRebound"], pForwardAI.AgentProfile["RAND_DIST_MinRebound"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_MinRebound"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_MinRebound"], pGuardAI.AgentProfile["RAND_DIST_MinRebound"])
	end
	return SensValue
end

function Pos_Dist_MaxRebound(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_MaxRebound"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_MaxRebound"], pCenterAI.AgentProfile["RAND_DIST_MaxRebound"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_MaxRebound"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_MaxRebound"], pForwardAI.AgentProfile["RAND_DIST_MaxRebound"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_MaxRebound"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_MaxRebound"], pGuardAI.AgentProfile["RAND_DIST_MaxRebound"])
	end
	return SensValue
end


function Pos_x_ReboundBall(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_X_ReboundBall"] + math.random(-pCenterAI.AgentProfile["RAND_X_ReboundBall"], pCenterAI.AgentProfile["RAND_X_ReboundBall"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_X_ReboundBall"] + math.random(-pForwardAI.AgentProfile["RAND_X_ReboundBall"], pForwardAI.AgentProfile["RAND_X_ReboundBall"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_X_ReboundBall"] + math.random(-pGuardAI.AgentProfile["RAND_X_ReboundBall"], pGuardAI.AgentProfile["RAND_X_ReboundBall"])
	end
	return SensValue
end

function Pos_y_MinReboundBall(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_Y_MinReboundBall"] + math.random(-pCenterAI.AgentProfile["RAND_Y_MinReboundBall"], pCenterAI.AgentProfile["RAND_Y_MinReboundBall"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_Y_MinReboundBall"] + math.random(-pForwardAI.AgentProfile["RAND_Y_MinReboundBall"], pForwardAI.AgentProfile["RAND_Y_MinReboundBall"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_Y_MinReboundBall"] + math.random(-pGuardAI.AgentProfile["RAND_Y_MinReboundBall"], pGuardAI.AgentProfile["RAND_Y_MinReboundBall"])
	end
	return SensValue
end

function Pos_y_MaxReboundBall(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_Y_MaxReboundBall"] + math.random(-pCenterAI.AgentProfile["RAND_Y_MaxReboundBall"], pCenterAI.AgentProfile["RAND_Y_MaxReboundBall"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_Y_MaxReboundBall"] + math.random(-pForwardAI.AgentProfile["RAND_Y_MaxReboundBall"], pForwardAI.AgentProfile["RAND_Y_MaxReboundBall"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_Y_MaxReboundBall"] + math.random(-pGuardAI.AgentProfile["RAND_Y_MaxReboundBall"], pGuardAI.AgentProfile["RAND_Y_MaxReboundBall"])
	end
	return SensValue
end


function Pos_z_ReboundBall(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_Z_ReboundBall"] + math.random(-pCenterAI.AgentProfile["RAND_Z_ReboundBall"], pCenterAI.AgentProfile["RAND_Z_ReboundBall"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_Z_ReboundBall"] + math.random(-pForwardAI.AgentProfile["RAND_Z_ReboundBall"], pForwardAI.AgentProfile["RAND_Z_ReboundBall"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_Z_ReboundBall"] + math.random(-pGuardAI.AgentProfile["RAND_Z_ReboundBall"], pGuardAI.AgentProfile["RAND_Z_ReboundBall"])
	end
	return SensValue
end

-- bhcho 070709 start
function DistMark(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_Mark"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_Mark"], pCenterAI.AgentProfile["RAND_DIST_Mark"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_Mark"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_Mark"], pForwardAI.AgentProfile["RAND_DIST_Mark"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_Mark"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_Mark"], pGuardAI.AgentProfile["RAND_DIST_Mark"])
	end
	return SensValue
end

function DistMaxMark(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_MaxMark"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_MaxMark"], pCenterAI.AgentProfile["RAND_DIST_MaxMark"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_MaxMark"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_MaxMark"], pForwardAI.AgentProfile["RAND_DIST_MaxMark"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_MaxMark"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_MaxMark"], pGuardAI.AgentProfile["RAND_DIST_MaxMark"])
	end
	return SensValue
end

function DistMinMove(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_MinMove"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_MinMove"], pCenterAI.AgentProfile["RAND_DIST_MinMove"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_MinMove"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_MinMove"], pForwardAI.AgentProfile["RAND_DIST_MinMove"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_MinMove"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_MinMove"], pGuardAI.AgentProfile["RAND_DIST_MinMove"])
	end
	return SensValue
end

function DistMinBlock(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_MinBlock"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_MinBlock"], pCenterAI.AgentProfile["RAND_DIST_MinBlock"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_MinBlock"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_MinBlock"], pForwardAI.AgentProfile["RAND_DIST_MinBlock"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_MinBlock"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_MinBlock"], pGuardAI.AgentProfile["RAND_DIST_MinBlock"])
	end
	return SensValue
end

function DistMaxBlock(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_MaxBlock"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_MaxBlock"], pCenterAI.AgentProfile["RAND_DIST_MaxBlock"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_MaxBlock"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_MaxBlock"], pForwardAI.AgentProfile["RAND_DIST_MaxBlock"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_MaxBlock"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_MaxBlock"], pGuardAI.AgentProfile["RAND_DIST_MaxBlock"])
	end
	return SensValue
end


function DistMinSteal(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_MinSteal"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_MinSteal"], pCenterAI.AgentProfile["RAND_DIST_MinSteal"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_MinSteal"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_MinSteal"], pForwardAI.AgentProfile["RAND_DIST_MinSteal"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_MinSteal"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_MinSteal"], pGuardAI.AgentProfile["RAND_DIST_MinSteal"])
	end
	return SensValue
end

function DistMaxSteal(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_MaxSteal"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_MaxSteal"], pCenterAI.AgentProfile["RAND_DIST_MaxSteal"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_MaxSteal"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_MaxSteal"], pForwardAI.AgentProfile["RAND_DIST_MaxSteal"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_MaxSteal"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_MaxSteal"], pGuardAI.AgentProfile["RAND_DIST_MaxSteal"])
	end
	return SensValue
end


function DistMinFaceUp(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_MinFaceUp"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_MinFaceUp"], pCenterAI.AgentProfile["RAND_DIST_MinFaceUp"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_MinFaceUp"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_MinFaceUp"], pForwardAI.AgentProfile["RAND_DIST_MinFaceUp"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_MinFaceUp"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_MinFaceUp"], pGuardAI.AgentProfile["RAND_DIST_MinFaceUp"])
	end
	return SensValue
end

function DistMaxFaceUp(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_MaxFaceUp"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_MaxFaceUp"], pCenterAI.AgentProfile["RAND_DIST_MaxFaceUp"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_MaxFaceUp"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_MaxFaceUp"], pForwardAI.AgentProfile["RAND_DIST_MaxFaceUp"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_MaxFaceUp"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_MaxFaceUp"], pGuardAI.AgentProfile["RAND_DIST_MaxFaceUp"])
	end
	return SensValue
end


function DistMinShoot(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_MinShoot"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_MinShoot"], pCenterAI.AgentProfile["RAND_DIST_MinShoot"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_MinShoot"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_MinShoot"], pForwardAI.AgentProfile["RAND_DIST_MinShoot"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_MinShoot"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_MinShoot"], pGuardAI.AgentProfile["RAND_DIST_MinShoot"])
	end
	return SensValue
end

function DistMaxShoot(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_MaxShoot"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_MaxShoot"], pCenterAI.AgentProfile["RAND_DIST_MaxShoot"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_MaxShoot"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_MaxShoot"], pForwardAI.AgentProfile["RAND_DIST_MaxShoot"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_MaxShoot"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_MaxShoot"], pGuardAI.AgentProfile["RAND_DIST_MaxShoot"])
	end
	return SensValue
end

function DistChangeMark(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_ChangeMark"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_ChangeMark"], pCenterAI.AgentProfile["RAND_DIST_ChangeMark"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_ChangeMark"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_ChangeMark"], pForwardAI.AgentProfile["RAND_DIST_ChangeMark"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_ChangeMark"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_ChangeMark"], pGuardAI.AgentProfile["RAND_DIST_ChangeMark"])
	end
	return SensValue
end

-- bhcho 070709 end


function AIPeriod(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["AI_Period"]
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["AI_Period"]
	else
		SensValue = pGuardAI.AgentProfile["AI_Period"]
	end
	return SensValue
end


function Pos_AgentProfile_Add(pos, ProfileName)
	local AddProfile = {}
	if pos==CENTER then
		AddProfile = pCenterAI.EditProfile_Patterns[ProfileName]
	elseif pos==FORWARD then
		AddProfile = pForwardAI.EditProfile_Patterns[ProfileName]
	else
		AddProfile = pGuardAI.EditProfile_Patterns[ProfileName]
	end
	
	if AddProfile~=nil then
		for ProfileIndex,ProfileValue in pairs(AgentProfile) do
			for AddIndex, AddValue in pairs(AddProfile) do
				if ProfileIndex == AddIndex and AddValue~=nil then			
					if pos==CENTER then
						pCenterAI.AgentProfile[ProfileIndex] =  pCenterAI.AgentProfile[ProfileIndex]  + AddValue
					elseif pos==FORWARD then
						pForwardAI.AgentProfile[ProfileIndex] =  pForwardAI.AgentProfile[ProfileIndex]  + AddValue
					else
						pGuardAI.AgentProfile[ProfileIndex] =  pGuardAI.AgentProfile[ProfileIndex]  + AddValue
					end
				end
			end
		end
		return true
	else
		return false
	end
end

--dofile("dreamAI/Script/minigame/Divecatch/AgentProfile.lua")

function PositionAction(pAgent)
	if StartP6(pAgent)==true or StartP7(pAgent)==true or StartP8(pAgent)==true or StartP9(pAgent)==true or StartP10(pAgent)==true or StartP11(pAgent)==true then
		return
	end
	
	if (StartP2(pAgent)==true and StartP3(pAgent)==true) or StartP5(pAgent)==true then
		Common(pAgent)
	elseif StartP4(pAgent)==true then
		Defence(pAgent)
	else
		Offence(pAgent)
	end
end

function CenterAI:Defence(pAgent)
	output("defence")
	local Prob={}
	Prob[1] = 0.0--self:DefenceStealIn(pAgent)
	Prob[2] = self:DefenceBlock(pAgent)
	Prob[3] = self:DefenceMoveMark(pAgent)
	Prob[4] = 0.0--self:DefenceMoveRebound(pAgent)
	Prob[5] = 0.0--self:DefenceFaceUp(pAgent)
	Prob[6] = 0.0--self:DefenceDisturb(pAgent)
	max, index = FindMax(Prob)

	self:Decision(pAgent, DefenceDecision, Prob)
end

function CenterAI:Common(pAgent)
	local Prob={}
	Prob[1] = self:CommonCatch(pAgent)
	Prob[2] = 0.0--self:CommonRebound(pAgent)
	Prob[3] = self:CommonMoveRebound(pAgent)
	max, index = FindMax(Prob)
	if max<1 then
		DefaultAction(pAgent)
	else
		self:Decision(pAgent, CommonDecision, Prob)
	end
end

function ForwardAI:Defence(pAgent)
	local Prob={}
	Prob[1] = 0.0--self:DefenceStealIn(pAgent)
	Prob[2] = self:DefenceBlock(pAgent)
	Prob[3] = self:DefenceMoveMark(pAgent)
	Prob[4] = 0.0--self:DefenceMoveRebound(pAgent)
	Prob[5] = 0.0--self:DefenceFaceUp(pAgent)
	Prob[6] = 0.0--self:DefenceDisturb(pAgent)
	max, index = FindMax(Prob)

	self:Decision(pAgent, DefenceDecision, Prob)
end

function ForwardAI:Common(pAgent)
	local Prob={}
	Prob[1] = self:CommonCatch(pAgent)
	Prob[2] = 0.0--self:CommonRebound(pAgent)
	Prob[3] = self:CommonMoveRebound(pAgent)
	max, index = FindMax(Prob)
	if max<1 then
		DefaultAction(pAgent)
	else
		self:Decision(pAgent, CommonDecision, Prob)
	end
end

function GuardAI:Defence(pAgent)
	local Prob={}
	Prob[1] = 0.0--self:DefenceStealIn(pAgent)
	Prob[2] = self:DefenceBlock(pAgent)
	Prob[3] = self:DefenceMoveMark(pAgent)
	Prob[4] = 0.0--self:DefenceMoveRebound(pAgent)
	Prob[5] = 0.0--self:DefenceFaceUp(pAgent)
	Prob[6] = 0.0--self:DefenceDisturb(pAgent)
	max, index = FindMax(Prob)

	self:Decision(pAgent, DefenceDecision, Prob)
end

function GuardAI:Common(pAgent)
	local Prob={}
	Prob[1] = self:CommonCatch(pAgent)
	Prob[2] = 0.0--self:CommonRebound(pAgent)
	Prob[3] = self:CommonMoveRebound(pAgent)
	max, index = FindMax(Prob)
	if max<1 then
		DefaultAction(pAgent)
	else
		self:Decision(pAgent, CommonDecision, Prob)
	end
end

function Pos_Prob_CanShoot(pos)
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_PROB_CanShoot"] + math.random(-pCenterAI.AgentProfile["RAND_PROB_CanShoot"], pCenterAI.AgentProfile["RAND_PROB_CanShoot"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_PROB_CanShoot"] + math.random(-pForwardAI.AgentProfile["RAND_PROB_CanShoot"], pForwardAI.AgentProfile["RAND_PROB_CanShoot"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_PROB_CanShoot"] + math.random(-pGuardAI.AgentProfile["RAND_PROB_CanShoot"], pGuardAI.AgentProfile["RAND_PROB_CanShoot"])
	end
	return SensValue
end
function Pos_Prob_GetAutoPassProb(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_PROB_GetAutoPassProb"] + math.random(-pCenterAI.AgentProfile["RAND_PROB_GetAutoPassProb"], pCenterAI.AgentProfile["RAND_PROB_GetAutoPassProb"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_PROB_GetAutoPassProb"] + math.random(-pForwardAI.AgentProfile["RAND_PROB_GetAutoPassProb"], pForwardAI.AgentProfile["RAND_PROB_GetAutoPassProb"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_PROB_GetAutoPassProb"] + math.random(-pGuardAI.AgentProfile["RAND_PROB_GetAutoPassProb"], pGuardAI.AgentProfile["RAND_PROB_GetAutoPassProb"])
	end
	return SensValue
end
function Pos_Prob_GetShootProb(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_PROB_GetShootProb"] + math.random(-pCenterAI.AgentProfile["RAND_PROB_GetShootProb"], pCenterAI.AgentProfile["RAND_PROB_GetShootProb"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_PROB_GetShootProb"] + math.random(-pForwardAI.AgentProfile["RAND_PROB_GetShootProb"], pForwardAI.AgentProfile["RAND_PROB_GetShootProb"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_PROB_GetShootProb"] + math.random(-pGuardAI.AgentProfile["RAND_PROB_GetShootProb"], pGuardAI.AgentProfile["RAND_PROB_GetShootProb"])
	end
	return SensValue
end
function Pos_Prob_CanBlock(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_PROB_CanBlock"] + math.random(-pCenterAI.AgentProfile["RAND_PROB_CanBlock"], pCenterAI.AgentProfile["RAND_PROB_CanBlock"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_PROB_CanBlock"] + math.random(-pForwardAI.AgentProfile["RAND_PROB_CanBlock"], pForwardAI.AgentProfile["RAND_PROB_CanBlock"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_PROB_CanBlock"] + math.random(-pGuardAI.AgentProfile["RAND_PROB_CanBlock"], pGuardAI.AgentProfile["RAND_PROB_CanBlock"])
	end
	return SensValue
end
function Pos_Prob_CanSteal(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_PROB_CanSteal"] + math.random(-pCenterAI.AgentProfile["RAND_PROB_CanSteal"], pCenterAI.AgentProfile["RAND_PROB_CanSteal"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_PROB_CanSteal"] + math.random(-pForwardAI.AgentProfile["RAND_PROB_CanSteal"], pForwardAI.AgentProfile["RAND_PROB_CanSteal"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_PROB_CanSteal"] + math.random(-pGuardAI.AgentProfile["RAND_PROB_CanSteal"], pGuardAI.AgentProfile["RAND_PROB_CanSteal"])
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
function Pos_Dist_Rebound(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_DIST_Rebound"] + math.random(-pCenterAI.AgentProfile["RAND_DIST_Rebound"], pCenterAI.AgentProfile["RAND_DIST_Rebound"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_DIST_Rebound"] + math.random(-pForwardAI.AgentProfile["RAND_DIST_Rebound"], pForwardAI.AgentProfile["RAND_DIST_Rebound"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_DIST_Rebound"] + math.random(-pGuardAI.AgentProfile["RAND_DIST_Rebound"], pGuardAI.AgentProfile["RAND_DIST_Rebound"])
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
function Pos_y_ReboundBall(pos) 
	if pos==CENTER then
		SensValue = pCenterAI.AgentProfile["SENS_Y_ReboundBall"] + math.random(-pCenterAI.AgentProfile["RAND_Y_ReboundBall"], pCenterAI.AgentProfile["RAND_Y_ReboundBall"])
	elseif pos==FORWARD then
		SensValue = pForwardAI.AgentProfile["SENS_Y_ReboundBall"] + math.random(-pForwardAI.AgentProfile["RAND_Y_ReboundBall"], pForwardAI.AgentProfile["RAND_Y_ReboundBall"])
	else
		SensValue = pGuardAI.AgentProfile["SENS_Y_ReboundBall"] + math.random(-pGuardAI.AgentProfile["RAND_Y_ReboundBall"], pGuardAI.AgentProfile["RAND_Y_ReboundBall"])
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

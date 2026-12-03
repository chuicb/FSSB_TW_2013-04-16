--dofile("dreamAI/Script/minigame/Tipinshoot/AgentProfile.lua")

function PositionAction(pAgent)
	if StartP6(pAgent)==true or StartP7(pAgent)==true or StartP8(pAgent)==true or StartP9(pAgent)==true or StartP10(pAgent)==true or StartP11(pAgent)==true then
		return
	end
	
	if (StartP2(pAgent)==true and StartP3(pAgent)==true) or StartP5(pAgent)==true then
		Common(pAgent)
	elseif StartP4(pAgent)==true then
		Defence(pAgent)
	end
end

function CenterAI:Defence(pAgent)
	local Prob={}
	Prob[1] = 0.0--self:DefenceStealIn(pAgent)
	Prob[2] = 0.0--self:DefenceBlock(pAgent)
	Prob[3] = self:DefenceMoveMark(pAgent)
	Prob[4] = self:DefenceMoveRebound(pAgent)
	Prob[5] = 0.0--self:DefenceFaceUp(pAgent)
	Prob[6] = 0.0--self:DefenceDisturb(pAgent)
	Prob[7] = 0.0--self:DefenceRebound(pAgent)
	max, index = FindMax(Prob)

	self:Decision(pAgent, DefenceDecision, Prob)
end

function ForwardAI:Defence(pAgent)
	local Prob={}
	Prob[1] = 0.0--self:DefenceStealIn(pAgent)
	Prob[2] = 0.0--self:DefenceBlock(pAgent)
	Prob[3] = self:DefenceMoveMark(pAgent)
	Prob[4] = self:DefenceMoveRebound(pAgent)
	Prob[5] = 0.0--self:DefenceFaceUp(pAgent)
	Prob[6] = 0.0--self:DefenceDisturb(pAgent)
	Prob[7] = 0.0--self:DefenceRebound(pAgent)
	max, index = FindMax(Prob)

	self:Decision(pAgent, DefenceDecision, Prob)
end

function GuardAI:Defence(pAgent)
	local Prob={}
	Prob[1] = 0.0--self:DefenceStealIn(pAgent)
	Prob[2] = 0.0--self:DefenceBlock(pAgent)
	Prob[3] = self:DefenceMoveMark(pAgent)
	Prob[4] = self:DefenceMoveRebound(pAgent)
	Prob[5] = 0.0--self:DefenceFaceUp(pAgent)
	Prob[6] = 0.0--self:DefenceDisturb(pAgent)
	Prob[7] = 0.0--self:DefenceRebound(pAgent)
	max, index = FindMax(Prob)

	self:Decision(pAgent, DefenceDecision, Prob)
end
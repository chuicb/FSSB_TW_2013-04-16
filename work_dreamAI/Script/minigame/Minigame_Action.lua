-----------------
-- ACTION
----------------

DIST_POINT_MAX = 0.5
FRAMECOUNTNEWDIR_UPDATE = 6
DIST_MARKLENGTH_MIN = 0.3

FrameCountNewDir = 0

CMiniAction = {}		

function GenDirKey(pAgent, NextDir)

-- bhcho 070613 회피 시작
--	if pAgent:GetPrevAction()~=MOVEMARK then -- bhcho 070709
	if true then
		iPlayer = FindInterruptPlayer(pAgent, NextDir)
		if iPlayer~=nil then
			aLoc = In:GetLocation(pAgent)
			bLoc = In:GetLocation(iPlayer)
			diffVect = bLoc-aLoc
			if diffVect:Length() <DIST_Evade then -- 좀더 상세한 정의 필요?
--				if math.atan2(NextDir:GetZ(), NextDir:GetX()) > math.atan2(diffVect:GetZ(), diffVect:GetX()) then -- bhcho 070628
-- bhcho 070628 시작
				a = math.atan2(NextDir:GetZ(), NextDir:GetX())
				b = math.atan2(diffVect:GetZ(), diffVect:GetX())
				if a<0 then
					a = 2*PI + a
				end
				if b<0 then
					b = 2*PI + b
				end
				Angle = 30.
				if diffVect:Length()<0.8 then
					Angle = 90
				elseif diffVect:Length()<1.2 then
					Angle = 45
				end
				if a > b then
-- bhcho 070628 끝
					NextDir = NextDir:RotateAboutGlobalY(-Angle*PI/180.) -- +/- bhcho 0629
--					NextDir = NextDir:RotateAboutGlobalY(ANGLE_Evade) -- +/- bhcho 0629
				else
					NextDir = NextDir:RotateAboutGlobalY(Angle*PI/180.) -- +/- bhcho 0629
--					NextDir = NextDir:RotateAboutGlobalY(-ANGLE_Evade) -- +/- bhcho 0629
				end
				
--[[				
				if aLoc:GetX()>11.5 then
					NextDir = NextDir:RotateAboutGlobalY(PI)
				end
				if aLoc:GetZ()< -6 then
					NextDir = NextDir:RotateAboutGlobalY(PI/2.)
				end
				if aLoc:GetZ()> 6 then
					NextDir = NextDir:RotateAboutGlobalY(-PI/2.)
				end
]]--
			end
		end
	end
-- bhcho 070613 회피 끝
	angle = math.atan2(NextDir:GetZ(), NextDir:GetX())*ANGLE_Total/PI
	if angle>=22.5*1. and angle<22.5*3. then
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_7) -- 북서
	elseif angle>=22.5*3. and angle<22.5*5. then
		pAgent:SetDirKeyCode(GF_KEYCODE_LEFT)
	elseif angle>=22.5*5. and angle<22.5*7. then
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_1)
	elseif angle>=22.5*7.  or angle <= (-22.5*7.) then
		pAgent:SetDirKeyCode(GF_KEYCODE_DOWN)
	elseif angle >= (-22.5*7.) and angle < (-22.5*5.) then
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_3)
	elseif angle >= (-22.5*5.) and angle < (-22.5*3.) then
		pAgent:SetDirKeyCode(GF_KEYCODE_RIGHT)
	elseif angle >= (-22.5*3.) and angle < (-22.5*1.) then
		pAgent:SetDirKeyCode(GF_KEYCODE_DIR_9)
	else
		pAgent:SetDirKeyCode(GF_KEYCODE_UP)
	end

	if pAgent:GetDirKeyCode() ~= pAgent:GetOldDirKeyCode() then -- bhcho 070514 잦은 방향 전환 방지
		state = In:GetState(pAgent)
--		if (state~=2) or (state==2 and FrameCount >= OldFrameCount+2) then
		if (FrameCount >= OldFrameCount+1) then
			stop(pAgent)
			Out:SendKeycode(pAgent, pAgent:GetDirKeyCode(), true)
			pAgent:SetOldDirKeyCode(pAgent:GetDirKeyCode())
			OldFrameCount = FrameCount		-- bhcho 070510 
		end
	end
end

function stop(pAgent)
	if In:GetState(pAgent) ~= STATE_STAND then
		Out:SendKeycode(pAgent, GF_KEYCODE_UP, false)
		Out:SendKeycode(pAgent, GF_KEYCODE_DOWN, false)
		Out:SendKeycode(pAgent, GF_KEYCODE_LEFT, false)
		Out:SendKeycode(pAgent, GF_KEYCODE_RIGHT, false)
		Out:SendKeycode(pAgent, GF_KEYCODE_DIR_7, false)
		Out:SendKeycode(pAgent, GF_KEYCODE_DIR_9, false)
		Out:SendKeycode(pAgent, GF_KEYCODE_DIR_1, false)
		Out:SendKeycode(pAgent, GF_KEYCODE_DIR_3, false)
		pAgent:SetOldDirKeyCode( GF_KEYCODE_NONE)
	end
end

function FindInterruptPlayer(pAgent, NextDir) -- bhcho 070613
	-- Input 함수 요청 (pAgent의 위치에서 NextDir 방향에 있는 상대편 agent 리턴, 없으면 nil
	Team = In:GetTeam(pAgent)
	local pOppPlayer = {}

	if Team==0 then
		pOppPlayer = In:GetClosestAgentTeam(1, In:GetLocation(pAgent))
	else
		pOppPlayer = In:GetClosestAgentTeam(0, In:GetLocation(pAgent))
	end

	if(pOppPlayer == nil) or (pOppPlayer == 0) then
		return nil
	end
		
	pLoc = In:GetLocation(pAgent)
	pOppLoc = In:GetLocation(pOppPlayer)
	
	if In:CheckAgentLocationByLocation(NextDir, In:GetLocation(pAgent), pOppPlayer)==true then
		return pOppPlayer
	end
	return nil
end
	
function CMiniAction:new(initval)
     initval = initval or {}
     setmetatable(initval, self)
     self.__index = self
     return initval
end
MiniAction = CMiniAction;

function CMiniAction:ShootFake(pAgent)
--	if In:GetState(pAgent)>=STATE_SHOOT and In:GetState(pAgent)<=STATE_GOSHOOT then
--		return
--	end
	if IsAttachBall(pAgent)~=true then
		return false
	end
	
	stop(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_D_, true) -- 어떤 때는 슈팅 실행 false 언제 눌러 줄까?
	return true
--	Out:DebugStr("Fake")
end

function CMiniAction:MoveReboundAction(pAgent, AI_ID)
	pAgent:SetPrevAction(MOVEREBOUND, AI_ID.nFrameCount)
	dest = (In:GetFinalPosition()+In:GetGoalLocation())/2
	NextDir = dest-In:GetLocation(pAgent) -- bhcho 070626
	if NextDir:Length()>DIST_MinMove then
		GenDirKey(pAgent, NextDir)
	else
		stop(pAgent)
	end
end

function CMiniAction:Block(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)
end
function CMiniAction:DriveDribble(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_A, true)
	GenDirKey(pAgent, SVector(0,0,1))	
	return true
end

function CMiniAction:FaceUp(pAgent)
	Out:SendKeycode(pAgent, GF_KEYCODE_W, true)
	return true
end

function CMiniAction:MoveRebound(pAgent)
	NextDir = In:GetBallLocation()-In:GetLocation(pAgent)
	if NextDir:Length()>0.5 then
		GenDirKey(pAgent, NextDir)
		return false
	else
		return self:Rebound(pAgent)
	end
end

function CMiniAction:Rebound(pAgent)
	pAgent:SetPrevAction(REBOUND, FrameCount)
	if (In:GetAttachBallPlayer() ~= nil) and (In:GetBallState() == BALLSTATE_LOSE) then
		return false
	end
	bLoc = In:GetBallLocation()
	aLoc = In:GetLocation(pAgent)
	Dir = bLoc - aLoc
	GenDirKey(pAgent, Dir)
	Out:SendKeycode(pAgent, GF_KEYCODE_D_, true)
	return true
end

function GetDefencePoint(pAgent, nCharID)
	if(nCharID == nil) then
		MarkAgent = GetAgentToMark(pAgent)

		AIPlayer = GetAIPlayer(pAgent)
		if AIPlayer~=nil then
			dist = In:GetDistance(AIPlayer, MarkAgent)
			if dist<1.0 then
				MarkAgent = GetAgentToMark(AIPlayer)
			end
		end

		if MarkAgent~=nil then
			bLoc = In:GetLocation(MarkAgent)

			Point = bLoc -- 그냥 추적...	
		
			Vect = SVector(DIST_Mark,0,0)
			Dir = In:GetGoalLocation()-bLoc -- bhcho 070627
			ang = math.atan2(Dir:GetZ(), Dir:GetX())
			if In:GetState(MarkAgent)~=STATE_MOVE then
				Point = bLoc + Vect:RotateAboutGlobalY(ang)
			else
				Point = bLoc + Vect:RotateAboutGlobalY(ang)*2
			end

			GoalLoc = In:GetGoalLocation();
			Point = Point - (Point-GoalLoc)/GoalLoc:Length()
			return Point
		end
		return nil
	else
		MarkAgent = In:GetAgentByID(nCharID)
		if MarkAgent==nil or MarkAgent==0 then
			return
		end
		bLoc = In:GetLocation(MarkAgent)

		Point = bLoc -- 그냥 추적...	

	--[[	if In:IsAttachBall(MarkAgent)==false then
			if bLoc:GetZ() < Z_MiddleBorder and bLoc:GetZ() > - Z_MiddleBorder then
				Point = bLoc + SVector(DIST_Mark,0,0)
			elseif bLoc:GetZ() >= Z_MiddleBorder then
				Point = bLoc + SVector(DIST_Mark , 0 , - DIST_Mark)
			else
				Point = bLoc + SVector(DIST_Mark,0,DIST_Mark)
			end
		else
			Dir  = In:GetDirection(MarkAgent)
			Point = bLoc + Dir:Normalize()
		end]]--
		
			GoalLoc = In:GetGoalLocation();
			Point = Point - (Point-GoalLoc)/GoalLoc:Length()
		return Point
	end
end

-- 마크하려 움직이는 중이면 true 움직임이 멈추면 false
function CMiniAction:MoveMark(pAgent, nCharID)
	aLoc = In:GetLocation(pAgent) 
	NextDir = GetDefencePoint(pAgent, nCharID)
	NextDir = NextDir - aLoc
	
	if NextDir:Length()>DIST_MARKLENGTH_MIN then -- 임시
		GenDirKey(pAgent, NextDir)
	--	EvadeMove(pAgent, NextDir)
		return true;
	else
		stop(pAgent)
		return false;
	end

end


-- 스틸해서 내가 공을 가지고 있다면 true를 리턴
function CMiniAction:StealIn(pAgent)
	if(In:IsAttachBall(pAgent)==false) then
		Out:SendKeycode(pAgent, GF_KEYCODE_S, true)
		return false
	end
	return true
end

function CMiniAction:DirectPassOut(pAgent)
	if(In:IsAttachBall(pAgent)==true) then
		Out:SendKeycode(pAgent, GF_KEYCODE_Q, true);
		return true
	end
	return false
end

function CMiniAction:PassOut(pAgent)
	if(In:IsAttachBall(pAgent)==true) then
		Out:SendKeycode(pAgent, GF_KEYCODE_S, true);
		return true
	end
	return false
end

function CMiniAction:FrameGenDirKey(pAgent, NextDir)
--	FrameCountNewDir = FrameCountNewDir + 1
	MyName(pAgent).nFrameCount = MyName(pAgent).nFrameCount + 1
	if (MyName(pAgent).nFrameCount) < FRAMECOUNTNEWDIR_UPDATE then
		return true
	end
	
	MyName(pAgent).nFrameCount = 0;
--	FrameCountNewDir = 0
	GenDirKey(pAgent, NextDir)		-- test
	return true
end

function CMiniAction:CatchBallMove(pAgent)
	-- 볼을 잡았다면 리턴
	if(In:IsAttachBall(pAgent) == true) then
		stop(pAgent);
		return false;
	end
	if(In:GetBallState() == BALLSTATE_SHOOT) then
		NextDir = In:GetGoalLocation() - In:GetLocation(pAgent);
	else
		NextDir = In:GetBallLocation() - In:GetLocation(pAgent);
	end
	
	FrameCountNewDir = FrameCountNewDir + 1
	if FrameCountNewDir < FRAMECOUNTNEWDIR_UPDATE then
		return true
	end
	
	FrameCountNewDir = 0	
	
	GenDirKey(pAgent, NextDir);
	return true
end

function CMiniAction:MoveToPoint(pAgent, StayPoint)	
	pLoc = In:GetLocation(pAgent)
	NextDir = StayPoint - pLoc
	len = NextDir:Length()
		
	if len < DIST_POINT_MAX then
		stop(pAgent)
		FrameCountNewDir = FRAMECOUNTNEWDIR_UPDATE		-- change immediatly the direction next update
		return false
	end
		
	FrameCountNewDir = FrameCountNewDir + 1
	if FrameCountNewDir < FRAMECOUNTNEWDIR_UPDATE then
		return true
	end
	
	FrameCountNewDir = 0	
	GenDirKey(pAgent, NextDir)
	
--	EvadeMove(pAgent, NextDir)
	return true
end

function CMiniAction:Move(pAgent, StayPoint)
	if(In:GetState(pAgent) ~= STATE_MOVE) then	-- 이전에 움직이던 상태가 아니라면
		MyName(pAgent).vStartMove = In:GetLocation(pAgent);	-- 그때의 좌표를 저장한다.
	end
	pLoc = In:GetLocation(pAgent)
	NextDir = StayPoint - pLoc
	len = NextDir:Length()
	
	CompDir1 = MyName(pAgent).vStartMove - StayPoint -- 처음 움직이기 시작한 위치에서 목적지 까지의 거리
	CompDir2 = MyName(pAgent).vStartMove - pLoc -- 처음 움직이기 시작한 위치에서 현재위치 까지의 거리
		
	if len < DIST_POINT_MAX then
		stop(pAgent)
		return false
	elseif CompDir1:Length() < CompDir2:Length() then
		stop(pAgent)
		return false	
	end
		
	MyName(pAgent).nFrameCount = MyName(pAgent).nFrameCount + 1
	if MyName(pAgent).nFrameCount < FRAMECOUNTNEWDIR_UPDATE then
		return true
	end
		
	MyName(pAgent).nFrameCount = 0
	GenDirKey(pAgent, NextDir)
	
--	EvadeMove(pAgent, NextDir)
	return true
end

function CMiniAction:Shoot(pAgent)
	-- stop agent and check ball
	stop(pAgent);
		
	if IsAttachBall(pAgent)~=true then
		return false
	end

	
	Loc = In:GetLocation(pAgent)
	
	if In:GetState(pAgent)<11 or In:GetState(pAgent)>15 then
		Out:SendKeycode(pAgent, pAgent:GetOldDirKeyCode(), false);
		pAgent:SetOldDirKeyCode( GF_KEYCODE_NONE);
		if Loc:GetX() > Dist_RimToShoot() then			--X_NearRim 
			Out:SendKeycode(pAgent, GF_KEYCODE_UP, true); -- 정면 슛 쏘게
			pAgent:SetOldDirKeyCode( GF_KEYCODE_UP); 
		else
			if Loc:GetZ() < 0. then -- bhcho 070510 : 에러 수정
				Out:SendKeycode(pAgent, GF_KEYCODE_LEFT, true) -- 정면 슛 쏘게
				pAgent:SetOldDirKeyCode( GF_KEYCODE_LEFT) 
			else
				Out:SendKeycode(pAgent, GF_KEYCODE_RIGHT, true) -- 정면 슛 쏘게
				pAgent:SetOldDirKeyCode( GF_KEYCODE_RIGHT)
			end
		end
		Out:SendKeycode(pAgent, GF_KEYCODE_D, true);
		Out:SendKeycode(pAgent, GF_KEYCODE_D_, true);
		return true;
	end
	return false;
end

#ifndef _FSGAMECOMMON_H
#define _FSGAMECOMMON_H


#define MAX_TEAM_NUM			2
#define	MAX_ROOM_MEMBER_NUM		10	//######

#define MAX_ROOM_PER_PAGE		8

////////////////////// Game Mode //////////////////////////////////////


#define CFCCODE_GMODE				0

#define CFGCODE_GMODE_NORMAL		0
#define CFGCODE_GMODE_1ON1			1
#define CFGCODE_GMODE_PRACTICE		8
#define CFGCODE_GMODE_3MAN			9
#define CFGCODE_GMODE_CHALLENGE		10
#define CFGCODE_GMODE_COMMANDER		11

#define GMODE_NORMAL_PLAYER				0
#define GMODE_NORMAL_COURT				1
#define GMODE_NORMAL_QUARTER			2
#define GMODE_NORMAL_DEFAULT_COURT		3
#define GMODE_NORMAL_DEFAULT_QUARTER	4

///////////////////////////////////////////////////////////////////////////


#define MAX_HALF_COURT_REGION_NUM		3
#define MAX_FULL_COURT_REGION_NUM		3


//////////// Game Result ////////////////

#define GAME_THUMBNAIL_NUM		6
#define THUMBNAIL_MIN_POINT		6
#define THUMBNAIL_MIN_POINT3	9
#define THUMBNAIL_MIN_ASIST		3
#define THUMBNAIL_MIN_REBOUND	3
#define THUMBNAIL_MIN_BLOCK		3
#define THUMBNAIL_MIN_STEAL		3


#define GAME_ESTIMATE_AAA	0
#define GAME_ESTIMATE_AA	1
#define GAME_ESTIMATE_A		2
#define GAME_ESTIMATE_B		3
#define GAME_ESTIMATE_C		4
#define GAME_ESTIMATE_D		5
#define GAME_ESTIMATE_F		6




//////////////////// Packet ////////////////////////////////////////////

#define S2C_CHANGE_LOBBY_RES	6003
#define C2S_CHANGE_LOBBY_REQ	6004

#define S2C_FS_USERRECORD_LIST		6005
#define C2S_FS_USERRECORD_LIST_REQ	6006

#define S2C_FS_AVATAR_SELECT_RES	6011
#define C2S_FS_AVATAR_SELECT_REQ	6012

#define S2C_FS_AVATAR_INFO_RES		6015
#define C2S_FS_AVATAR_INFO_REQ		6016

#define S2C_TEAM_MEMBER_RES			6017
#define C2S_TEAM_MEMBER_REQ			6018

#define C2S_TEAM_CHANGE_REQ			6020

#define C2S_READY_REQ				6022
#define S2C_READY_RES				6023

#define C2S_PLAY_READY_OK_REQ		6024
#define S2C_GAMESTART_RES			6025

#define C2S_READYHOST_RES			6026
#define S2C_READYHOST_REQ			6027

#define C2S_SCORE_ADD_REQ			6028
#define S2C_SCORE_ADD_RES			6029

#define S2C_INITIALGAME_REQ			6030
#define C2S_INITIALGAME_RES			6031

#define C2S_CHANGE_GAME_MODE_REQ	6032
#define S2C_CHANGE_GAME_MODE_RES	6033

#define C2S_ROOM_INFO_IN_ROOM_REQ	6034

#define S2C_ATTENTION_PLAYER		6036


#define S2C_CONNECT_HOST_REQ		6037		//// ȣ��Ʈ�� �����϶�� ��Ŷ �߰� 2006 4 21 sclee

#define FS_AVATAR_SELECT_OP_CREATE	1
#define FS_AVATAR_SELECT_OP_DELETE	2
#define FS_AVATAR_SELECT_OP_UPDATE	3
#define FA_AVATAR_SELECT_OP_CLEAR	4

#define C2S_USER_INFO_REQ			6038
#define S2C_USER_INFO_RES			6039


#define C2S_CHANGE_COURT_REQ		6040
#define S2C_CHANGE_COURT_RES		6041

#define C2S_UDP_RESPONSE_RES		6042
#define S2C_UDP_RESPONSE_REQ		6043

#define C2S_ROOM_MEMBER_REQ			6044
#define S2C_ROOM_MEMBER_RES			6045

#define C2S_GAMESTART_PAUSE_REQ		6046
#define S2C_GAMESTART_PAUSE_RES		6047

#define C2S_USER_IPADDRESS_RES		6048
#define S2C_USER_IPADDRESS_REQ		6049

#define S2C_ROOM_IPADDRESS_RES		6050

#define C2S_GAME_START_FAIL_REQ		6052


#define C2S_CHANGE_ROOM_PASS_REQ	6053
#define S2C_CHANGE_ROOM_PASS_RES	6054

#define C2S_CHANGE_POSITION_REQ		6055
#define S2C_CHANGE_POSITION_RES		6056

#define S2C_CHANGE_POSITION_SLOTNUM_REQ		6057

#define C2S_GAME_START_HALFTIME_REQ			6058
#define S2C_GAME_START_HALFTIME_RES			6059
#define S2C_GAME_START_HALFTIME_NOW_RES		6060


#define C2S_ENTER_ITEMPAGE_REQ		6061
#define S2C_ENTER_ITEMPAGE_RES		6062


#define C2S_EXIT_ITEMPAGE_REQ		6063
#define S2C_EXIT_ITEMPAGE_RES		6064


#define C2S_USERITEM_LIST_REQ		6065
#define S2C_USERITEM_LIST_RES		6066

#define C2S_SHOPITEM_LIST_REQ		6067
#define S2C_SHOPITEM_LIST_RES		6068


#define C2S_ITEM_SELECT_REQ			6069
#define FS_ITEM_OP_USE				0
#define FS_ITEM_OP_REMOVE			1
#define FS_ITEM_OP_BUY				2
#define FS_ITEM_OP_SEND				3
#define FS_ITEM_OP_SELL				4
//#define FS_ITEM_OP_DELETE			5
#define FS_ITEM_OP_LIST				6
#define FS_ITEM_OP_USE_TRY			7
#define FS_ITEM_OP_UNIFORM_BUY		8
#define FS_ITEM_OP_UNIFORM_USE_TRY	9
#define S2C_ITEM_SELECT_RES			6070

#define S2C_AVATAR_FEATURE_RES		6071

#define C2S_RESET_FEATURE_REQ		6073

#define C2S_AVATAR_SELECT_INITEM_REQ	6075

#define S2C_MONEY_CHANGE_RES		6077
#define C2S_CASH_INFO_REQ			6078

#define C2S_SHOPITEM_SELECT_REQ		6079
#define S2C_SHOPITEM_SELECT_RES		6080

#define C2S_LOGOUT_REQ				6081
#define S2C_LOGOUT_RES				6082


#define S2C_TCP_CONNECT_READY_REQ	6083
#define C2S_TCP_CONNECT_READY_RES	6084

#define C2S_GAME_START_OK_REQ		6085

#define S2C_GAME_BONUS_NOTICE_REQ	6086	// ���� ���� �� ���� ����� ǥ�� 

#define S2C_UNIFORM_ENABLE			6087
#define C2S_SELECT_UNIFORM_REQ		6089
#define S2C_SELECT_UNIFORM_RES		6090


#define C2S_SELECT_CHAT_TAB_REQ		6091

#define S2C_LOADGAME_REQ			6093


#define C2S_SEND_CHARACTER_CHECK_REQ	6094	//// 2006 08 29 �߰��� sclee  ������ ���̵� ���� �����ֱ� 
#define S2C_SEND_CHARACTER_CHECK_RES	6095	//// 2006 08 29 �߰��� sclee  


#define C2S_ENTER_SKILLPAGE_REQ		6101
#define S2C_ENTER_SKILLPAGE_RES		6102

#define C2S_EXIT_SKILLPAGE_REQ		6103
#define S2C_EXIT_SKILLPAGE_RES		6104

#define C2S_SKILL_LIST_REQ			6105
#define S2C_SKILL_LIST_RES			6106

#define C2S_BUY_SKILL_REQ			6107
#define S2C_BUY_SKILL_RES			6108

#define S2C_STAT_CHANGE_REQ			6110

#define C2S_AVATAR_SELECT_INSKILL_REQ	6112

#define C2S_USER_SKILL_INVENTORY_REQ	6113
#define S2C_USER_SKILL_INVENTORY_RES	6114

#define C2S_USER_SKILL_SLOT_REQ			6115
#define S2C_USER_SKILL_SLOT_RES			6116

#define	C2S_INSERT_TO_SLOT_REQ			6117
#define	S2C_INSERT_TO_SLOT_RES			6118

#define C2S_INSERT_TO_INVENTORY_REQ		6119
#define S2C_INSERT_TO_INVENTORY_RES		6120
#define INSERT_INVENTORY_ONE	0
#define INSERT_INVENTORY_ALL	1


////// ������ ���������� ������ ���� 2006 06 04 sclee
#define C2S_UNIFORM_LIST_REQ			6121
#define S2C_UNIFORM_LIST_RES			6122

#define C2S_SET_USE_UNIFORM_REQ			6123
#define S2C_SET_USE_UNIFORM_RES			6124

//////////// ��ŷ��������Ŷ /////////////
#define C2S_ENTER_RANKING_REQ			6151
#define S2C_ENTER_RANKING_RES			6152
#define C2S_TOTAL_RANKING_REQ			6153
#define S2C_TOTAL_RANKING_RES			6154
#define C2S_CHANGE_RANK_COMMENT_REQ		6155
#define S2C_CHANGE_RANK_COMMENT_RES		6156
#define C2S_USER_RANKING_REQ			6157
#define S2C_USER_RANKING_RES			6158
#define C2S_EXIT_RANKING_REQ			6159
#define S2C_EXIT_RANKING_RES			6160

///////////// ///////////////////////////////

//////////// Ŭ����ŷ������ ////////////////
#define C2S_CLUB_RANK_LIST_REQ			6161
#define S2C_CLUB_RANK_LIST_RES			6162

#define C2S_CLUB_RANK_REQ				6163
#define S2C_CLUB_RANK_RES				6164

////////////////////////////////////////////////



#define S2C_CHANNEL_TYPE				6251

///////////////////////////////////////////////




// ���� Ŭ���̾�Ʈ ���� üŷ 
// ������ CRC�� ���� ���� ����� �ѹ� �׸��� �Ϲ� ���� �뿡 ���� �Ǵ� ������ �Ǵ� ������ ����ϸ� üũ
const int MAX_SENDCRC_CHECK_TREM	= 40000;		// 40�ʸ��� CRCüũ ��Ŷ�� ����
const int MAX_CRC_TIMEOUT_CNT		= 3;			// 3���̻� time out�� ���ӵǸ� ���� ����
#ifdef _Joycity_
	const int MAX_CRC_PACKET_WAIT_TICK	= 7000;		// 10�ʵ��� ���� ������ ���� ����.
#else
	const int MAX_CRC_PACKET_WAIT_TICK	= 14000;		// 10�ʵ��� ���� ������ ���� ����.
#endif

#define S2C_ANTICPSVR_REQ		6381	//	BYTE	ANTICPSVRREQLEN(164)
#define C2S_ANTICPSVR_ACK		6382	//	BYTE	ANTICPSVRREQLEN(40) 
#define S2C_ANTICPSVR_RES		6383	//	DWORD 

#define C2S_ANTICPGUID_REQ		6385	//  Ŭ���̾�Ʈ�� ������ GUID��û
#define S2C_ANTICPGUID_ACK		6386	//  �������� Ŭ���̾�Ʈ�� GUID ����




// ����, ģ��, ���� packet /////////////// kjs. 2005. 5.19

//enum { USER_ST_OFFLINE = 0, USER_ST_ONLINE, USER_ST_PLAYING, USER_ST_SHOP };	// ���� ���� 
#define S2C_FRIEND_LIST			6300
#define S2C_PAPER_LIST			6301
#define S2C_PRESENT_LIST		6302

#define C2S_PAPER_INFO_REQ		6305
#define S2C_PAPER_INFO_RES		6306
#define C2S_PRESENT_INFO_REQ	6307
#define S2C_PRESENT_INFO_RES	6308
									
#define C2S_ACCEPT_PRESENT		6309

#define C2S_SEND_PAPER			6310
#define S2C_SEND_PAPER			6311
#define S2C_RECV_PAPER			6314
#define S2C_RECV_PRESENT		6315
#define C2S_DEL_PAPER_REQ		6316
#define S2C_DEL_PAPER_RES		6317		

#define C2S_MSG_TO_ALLFRIEND	6320
#define C2S_MSG_TO_FRIEND		6321
#define S2C_MSG_AT_FRIEND		6322

#define C2S_ADD_FRIEND_REQ		6330
#define S2C_ADD_FRIEND_RES		6331
		
#define C2S_DEL_FRIEND_REQ		6335
#define S2C_DEL_FRIEND_RES		6336

#define S2C_USER_STATUS_UPDATE	6340

#define S2C_ACCEPT_PRESENT_RESULT	6341		//�����ޱ⿡ ���� ���

#define S2C_CHANGE_FRIEND_USERID	6342	//// ģ�����̵� �ٲ�� �˸��� 2006 09 08 

// ����, ģ��, ���� packet //////////////////// kjs. 2005. 5.19

// Ŭ�� ���� ��Ŷ /////// kjs. 2005. 7. 19
// 6410 ~ 6599	: game <-> client

#define C2S_ENTER_CLUB_REQ			6411
#define S2C_ENTER_CLUB_RES			6412

#define C2S_EXIT_CLUB_REQ			6413
#define S2C_EXIT_CLUB_RES			6414

#define S2C_CLUB_MEMBER_LIST		6420	// ���� ���� ��� ����Ʈ 
#define S2C_CLUB_MEMBER_UPDATE		6421
#define S2C_CLUB_MYADMINLEV_UPDATE	6422
#define S2C_CLUB_MEMBER_DEL			6423

#define C2S_CLUB_MEMBER_REQ			6424	// �Ϲ��ε��� ���� �ִ� ��� ����Ʈ 
#define S2C_CLUB_MEMBER_RES			6425

#define C2S_CLUB_ADMIN_MEMBER_REQ	6426	// ���� ������ ��� ����Ʈ ��û
#define S2C_CLUB_ADMIN_MEMBER_RES	6427		

#define C2S_CLUB_MEMBER_ADMIN_UPDATE	6428		// ��� ���� ������Ʈ 
#define S2C_CLUB_MEMBER_ADMIN_UPDATE	6429


#define C2S_CLUB_LIST_REQ			6440
#define S2C_CLUB_LIST_RES			6441

#define C2S_CLUB_PR_LIST_REQ		6442
#define S2C_CLUB_PR_LIST_RES		6443
#define C2S_CLUB_ADD_PR				6444	// �亯�� ���� ������ client���� ���� üũ �����ϰ� �����ص� �����ִ°� ����

#define C2S_CLUB_SINFO_REQ			6445
#define S2C_CLUB_SINFO_RES			6446

#define C2S_CLUB_SINFO_MODIFY_REQ	6447
#define S2C_CLUB_SINFO_MODIFY_RES	6448


#define C2S_CLUB_CREATE_REQ			6450	
#define S2C_CLUB_CREATE_RES			6451

#define C2S_CLUB_DESTROY_REQ		6452
#define S2C_CLUB_DESTROY_RES		6453

#define C2S_CLUB_JOIN_REQ			6454	
#define S2C_CLUB_JOIN_RES			6455

#define C2S_CLUB_BREAK_REQ			6456
#define S2C_CLUB_BREAK_RES			6457


#define C2S_CLUB_NOTICE_REQ			6460
#define S2C_CLUB_NOTICE_RES			6461
#define C2S_CLUB_ADD_NOTICE_REQ		6462
#define S2C_CLUB_ADD_NOTICE_RES		6463

#define C2S_CLUB_LINENOTICE_REQ		6470
#define S2C_CLUB_LINENOTICE_RES		6471
#define C2S_CLUB_ADD_LINENOTICE_REQ	6472
#define S2C_CLUB_ADD_LINENOTICE_RES	6473


#define C2S_CLUB_UNIFORM_LIST_REQ	6480
#define S2C_CLUB_UNIFORM_LIST_RES	6481

#define C2S_CLUB_UNIFORM_USING_REQ	6482
#define S2C_CLUB_UNIFORM_USING_RES	6483

#define C2S_CLUB_UNIFORM_USE_TRY_REQ	6484
#define S2C_CLUB_UNIFORM_USE_TRY_RES	6485


#define C2S_CLUB_ADD_MARK_REQ		6490
#define S2C_CLUB_ADD_MARK_RES		6491
#define C2S_CLUB_ADD_MARK_COMPLEAT	6492
#define S2C_CLUB_MARK_UPDATE		6493


#define S2C_CHANGE_CLUB_NEMBER_USERID	6494	//// Ŭ��������̵�  �ٲ�� �˸��� 2006 09 08 

// Ŭ�� ���� ��Ŷ /////// kjs. 2005. 7. 19


/////////////////////////////////////////���� ���� ��Ŷ 7000 ~ 7500

#define S2C_QUARTER_START		7001

#define C2S_EXTRA_QUARTER_START	7003

#define C2S_PLAY_SCENE_REQ		7004

#define S2C_PLAY_SCENE_START	7005
#define C2S_PLAY_SCENE_END		7006

#define S2C_TURN_START_EVENT_REQ	7007
#define C2S_TURN_START_EVENT		7008

#define S2C_TURN_END_EVENT_REQ	7009
#define C2S_TURN_END_EVENT		7010

#define S2C_QUARTER_END			7011
#define C2S_QUARTER_END_ACK		7012

#define S2C_GAME_END			7013

#define S2C_TURN_START			7017

#define C2S_SHOOT				7014
#define C2S_COUNTER_START		7016

#define C2S_TIME_REQ			7020
#define S2C_TIME_START			7021				
#define S2C_TIME_END			7023

#define S2C_DISPLAY_COUNTER		7025

#define C2S_REBOUND				7028
#define C2S_ASIST				7030
#define C2S_STEAL				7032
#define C2S_BLOCK				7034
#define C2S_PICKUP_BALL			7036
#define S2C_PLAY_READY_REQ		7037

#define S2C_TURN_END			7039

#define S2C_QUARTER_END_EVENT_REQ	7041

#define S2C_THUMBNAIL_RECORD	7043

#define S2C_DRAW_GAME			7045


#define C2S_GAME_RESULT_REQ			7051
#define S2C_GAME_RESULT_RES			7052
#define C2S_GAME_POG_REQ			7053
#define S2C_GAME_POG_RES			7054

#define C2S_GAMEEXIT_REQ			7061


#define S2C_GAME_TERMINATED_REQ		7063
#define C2S_GAME_TERMINATED_RES		7064


#define C2S_PEER_DISCONNECTED_REQ	7065
#define S2C_PEER_DISCONNECTED_RES	7066

#define C2S_GAME_TIME_RES			7067
//#define S2C_GAME_TIME_RES			7068


#define C2S_CHECK_GAME_PLAY_REQ		7069


#define S2C_OBSERVER_LOG_RES		7070

/////////////// Lobby Add //////////////////////////
#define C2S_EXIT_TRAINING_REQ		7101
#define S2C_EXIT_TRAINING_RES		7102

#define C2S_SET_OPTION_REQ			7103
#define S2C_SET_OPTION_RES			7104
#define OPTION_TYPE_INVITE		0			
#define OPTION_TYPE_WHISPER		1
#define OPTION_TYPE_MAIL		2		


#define C2S_EXIT_USERLIST			7105	


#define C2S_QUICK_ROOM_INFO_REQ		7107 //�ٷΰ��� �Ҷ� �� ���� ��û
#define S2C_QUICK_ROOM_INFO_RES		7108

#define S2C_SET_OPTION_LIST			7110	// �ɼ� ���� BYTE opt[];  opt[OPTION_TYPE_INVITE], ....
#define MAX_OPTION_LIST			8

////////////// Character ////////////////////////
#define S2C_POSITION_SELECT_REQ		7201
#define C2S_POSITION_SELECT_RES		7202

#define S2C_LEAGUE_UP_REQ			7203
#define C2S_LEAGUE_UP_RES			7204


#define POSITION_TYPE_SEND		0   //change req
#define POSITION_RESULT			1   //result

/////////////// Room Add ///////////////////////////////

#define S2C_TEAM_INFO_IN_ROOM		7301
#define C2S_TEAM_INFO_IN_ROOM		7302


#define C2S_LOADING_PROGRESS_SND	7303
#define S2C_LOADING_PROGRESS_RES	7304

#define C2S_PING_CHECK_REQ			7305
#define C2S_PING_CHECK_RES			7306


#define C2S_CHANGE_TEAM_MEMBER_NUM_REQ	7307	/// ���뿡�� ������� �ٲٱ� 
#define S2C_CHANGE_TEAM_MEMBER_NUM_RES	7308


////////////////////////////////////////////////////


////////////// Team Match /////////////////////////

#define C2S_WAIT_TEAM_LIST_REQ		8001
#define S2C_WAIT_TEAM_LIST_RES		8002

#define C2S_READY_TEAM_LIST_REQ		8003
#define S2C_READY_TEAM_LIST_RES		8004

#define C2S_ENTER_WAIT_TEAM_REQ			8005
#define S2C_ENTER_WAIT_TEAM_RES			8006

#define C2S_EXIT_WAIT_TEAM_REQ			8007
#define S2C_EXIT_WAIT_TEAM_RES			8008

#define C2S_ENTER_READY_TEAM_REQ		8009
#define S2C_ENTER_READY_TEAM_RES		8010

#define C2S_CANCEL_TEAM_MATCH_REQ		8011
#define S2C_CANCEL_TEAM_MATCH_RES		8012


#define C2S_REG_TEAM_REQ			8013
#define S2C_REG_TEAM_RES			8014

#define C2S_CANCEL_REG_TEAM_REQ			8015
#define S2C_CANCEL_REG_TEAM_RES			8016


#define S2C_GOTO_TEAM_MODE_REQ		8017
#define C2S_GOTO_TEAM_MODE_RES		8018


#define C2S_CREATE_TEAM_REQ			8019
#define S2C_CREATE_TEAM_RES			8020

#define C2S_TEAM_POWER_REQ			8021
#define S2C_TEAM_POWER_RES			8022

#define C2S_TEAM_INFO_IN_TEAM_REQ	8023
#define S2C_TEAM_INFO_IN_TEAM_RES	8024

#define C2S_CHANGE_TEAM_INFO_REQ	8025

#define C2S_REQUEST_TEAM_MATCH_REQ	8027
#define S2C_REQUEST_TEAM_MATCH_RES	8028

#define C2S_CLUB_TEAM_LIST_REQ		8029


///////////////////////////////////////////////////

#define G2R_USER_SEASONRANK_REQ		10001
#define R2G_USER_SEASONRANK_RES		10002


#define G2R_USER_TOTALRANK_REQ		10003
#define R2G_USER_TOTALRANK_RES		10004

#define G2R_USER_RANK_REQ			10005
#define R2G_USER_RANK_RES			10006

// Added by NIY - 2006.09.04
// Ŭ���� �ߺ� ó��
#define C2S_DUPLICATION_CLUBNAME_REQ	10010
#define S2C_DUPLICATION_CLUBNAME_RES	10011

#define C2S_CHECK_DUPLICATION_CLUBNAME_REQ	10012
#define S2C_CHECK_DUPLICATION_CLUBNAME_RES	10013

#define C2S_SET_DUPLICATION_CLUBNAME_REQ	10014
#define S2C_SET_DUPLICATION_CLUBNAME_RES	10015

////////////////////////// structure ////////////////

typedef struct SFSCounter
{
	int  iCounter;
	BOOL bIsPause;

	void CountDown()
	{
		if(!bIsPause)
		{
			
			if( iCounter > 0 )
			{
				iCounter--;
			}
		}
	}

	void CountUp()
	{
		if(!bIsPause)
		{
			if( iCounter < 2090000000 )
			{
				iCounter++;
			}
		}
	}

	void SetPause(BOOL bPause)
	{
		bIsPause = bPause;
	}

	void Reset(int iInCounter = 0)
	{
		iCounter = iInCounter;
		bIsPause = TRUE;
	}

	SFSCounter()
	{
		Reset();
	}

}SFSCounter;


typedef struct SFSGameModeInfo
{
	int iGameMode;
	int iParamNum;
	int iParam[MAX_GAMEMODE_PARAM_NUM];

	SFSGameModeInfo()
	{
		Reset();
	}

	void Reset()
	{
		iGameMode = -1;
		iParamNum = -1;
		for(int i=0;i<MAX_GAMEMODE_PARAM_NUM;i++)
			iParam[i] = -1;
	}
} SFSGameModeInfo;


typedef struct SFSUDPCheckInfo
{
	char  szGameID[MAX_USERID_LENGTH+1];
	int	  iIPFromCount;
	int   iLocalIPCount;
	int	  iIPFromResponseTime;
	int	  iLocalIPResponseTime;


	SFSUDPCheckInfo()
	{
		Reset();
	}
	
	void Reset()
	{
		memset( szGameID , 0 , sizeof(char) * (MAX_USERID_LENGTH+1) );
		iIPFromCount = 0;
		iLocalIPCount = 0;
		iIPFromResponseTime = 0;
		iLocalIPResponseTime = 0;

	}

}SFSUDPCheckInfo;

typedef struct SPOGRecord
{
	char szGameID[MAX_USERID_LENGTH+1];
	int  iLv;
	int  iPoint2;
	int  iPoint3;
	int  iRebound;
	int  iSteal;
	int  iAsist;
	int  iBlock;
	int  iPoint2Rate;
	int  iPoint3Rate;
} SPOGRecord;



#define DEFAULT_TEAMNUM_PER_PAGE	8


#define MAX_TEAM_NAME_LENGTH	32
#define MAX_TEAM_PASS_LENGTH	16

#define TEAM_INFO_SIZE			128


typedef struct STeamInfo
{
	char			szName[MAX_TEAM_NAME_LENGTH+1];
	char			szPass[MAX_TEAM_PASS_LENGTH+1];
	UINT			uTeamID;
	UINT			uCurrentUserCount;
	UINT			uMaxUser;
	UINT			uTeamType; 

	STeamInfo() 
	{
		uCurrentUserCount = 0;
		szName[MAX_TEAM_NAME_LENGTH] = 0;
		szPass[MAX_TEAM_PASS_LENGTH] = 0;
		strcpy(szName, "DEFAULT TEAM");
		strcpy(szPass, "");
		uMaxUser = 3;
		uTeamType = 0;
	};

}STeamInfo;



//////////////////////// ���̼� ���� ///////////
///////////////////// sclee 2006 04 14 ////////

#define MAX_MISSION_NAME_LENGTH			32

typedef struct STeamMission
{
	int  iNumber;
	char szName[MAX_MISSION_NAME_LENGTH+1];

	int iparam0;
	int iparam1;
	int iparam2;
	int iparam3;
	int iexp;
	int ipoint;
}STeamMission;





///// NetWork Check Data Index //////////////
#define MAX_ADDRESS_TYPE	4
#define IP_FROM_HOST		0
#define IP_FROM_CLIENT		1
#define IP_LOCAL_HOST		2
#define IP_LOCAL_CLIENT		3




//////////// ĳ���� ���̵� 5�� �����ϴ� �ӽñ���ü /////////

typedef struct SGameIDList
{

	char szGameIDList[5][MAX_USERID_LENGTH+1];

	SGameIDList()
	{
		memset(szGameIDList,0, (MAX_USERID_LENGTH+1)*5);
	};


}SGameIDList;



///////////////// ������ �Ӽ����� PC�� -> FSCommon.h ���� �Űܾ���   2006 07 14 sclee
#define PCROOM_BONUS_EXP_POINT_PROPERTY_MIN			191   //// PC����� ����
#define PCROOM_BONUS_EXP_POINT_PROPERTY_MAX			199   //// PC����� ����



//// �κ񿡼� ������ broadcast�Ҷ� ����� ������ struct  2006 09 14 sclee

typedef struct SLobbyTeamInfo
{

	int iTeamIdx;			/// ����ȣ
	int iClubSerialNum;			/// Ŭ����ȣ
	BYTE bSvrGroup;			/// ��������
	int iGameMode;			/// ����,Ǯ
	
	
}SLobbyTeamInfo;




#endif


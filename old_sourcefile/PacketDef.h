/*
Author : Jo, Young Seok
Date   : 10/20/2003
Desc   : Packet definition.
*/

#ifndef _PACKETDEF_H__
#define _PACKETDEF_H__

//#define C2H_CHARACTER_CHARSTATE   1100   // send client to host server.


#define C2H_USER_LOGIN            1101   // send client to host server.
#define C2H_USER_LOGOUT           1102   // send client to host server.
#define C2H_USER_REQUEST          1103
#define C2H_WITHBALL_REQUEST      1104


//#define C2H_CHARACTER_STATE       1000   // send client to host server.
//#define C2H_CHARACTER_STARTPOS  1001
//#define C2H_CHARACTER_STOPPOS   1002
#define C2H_CHARACTER_INFO        1000

#define C2H_CHARACTER_MOVE        1001
#define H2C_CHARACTER_MOVE        2001

#define C2H_CHARACTER_STOP        1002
#define C2H_CHARACTER_PASSOUT     1003
#define C2H_CHARACTER_PASSIN      1004
#define C2H_CHARACTER_PUTBALL     1005 // not use
#define C2H_CHARACTER_GETBALL     1006 // not use
#define C2H_CHARACTER_SHOOT       1007
#define C2H_CHARACTER_BLOCK       1008
#define C2H_CHARACTER_STEALIN     1009
#define C2H_CHARACTER_STEALOUT    1010
#define C2H_CHARACTER_REBOUND     1011
#define C2H_CHARACTER_DRIVEIN     1012
#define C2H_CHARACTER_CATCH       1013
#define C2H_CHARACTER_SHOOTOUT    1014 // [REFACTORYING]
#define C2H_CHARACTER_HANDCHANGE  1015
#define C2H_CHARACTER_TIPIN       1016
#define C2H_CHARACTER_TIPOUT      1017
#define C2H_CHARACTER_ALLYOOP     1018
#define C2H_CHARACTER_CROSSOVER   1019
#define C2H_CHARACTER_CHECK       1020
#define C2H_CHARACTER_COLLISION   1021
#define C2H_CHARACTER_SCREEN      1022
#define C2H_CHARACTER_FACEUP      1023
#define C2H_CHARACTER_BOXOUT      1024
#define C2H_CHARACTER_BACKDOWN    1025
#define C2H_CHARACTER_PASSREQ     1026
#define C2H_CHARACTER_PIVOT       1027
#define C2H_CHARACTER_DOWN        1028
#define C2H_CHARACTER_BLOCK2      1029
#define C2H_CHARACTER_BLOCKRESULT 1030
#define C2H_CHARACTER_GOALINAFTER 1031
#define C2H_CHARACTER_BALLCLEAR   1032
#define C2H_CHARACTER_POSINFO     1033
#define C2H_CHARACTER_SETSTATE    1034
#define C2H_BROADCAST_SOUND       1035

///////////////////////////////////////////
#define C2H_INPUT_SIGNAL          1050
#define C2H_DASHDRIBBLE_INFO      1060 // added by findfun. [Full]


///////////////////////////////////////////


//#define PACKET_CHARACTER_MOVE     2001



#define C2H_BALL_BLOCK            1200
#define C2H_BALL_STEAL            1201
#define C2H_NETWORK_CHECK		  1105
#define H2C_NETWORK_CHECK_RES	  1106

//#define C2H_CHARACTER_GONEXTSTATE 1003


#define MAX_LOGINTIME_LENGTH		20
#define MAX_IPADDRESS_LENGTH		15
#define MAX_UKEY_LENGTH				36
#define MAX_FSUKEY_LENGTH			32
#define MAX_LOGINID_LENGTH			14
#define MAX_PASSWORD_LENGTH			8
#define MAX_CHANNELNAME_LENGTH		40
#define MAX_BUFFER_LENGTH			8192
#define MAX_ROOM_NAME_LENGTH		32
#define MAX_ROOM_PASS_LENGTH		16
#define MAX_CHARDELETE_PASS_LENGTH	7
#define MAX_CHAT_LENGTH				72
#define MAX_COMMENT_LENGTH			30
#define MAX_ITEMNAME_LENGTH			40
#define MAX_SKILLNAME_LENGTH		40
#define MAX_SKILLCOMMENT_LENGTH		100
#define MAX_CLUBNAME_LENGTH			20
#define MAX_MSGTITLE_LENGTH			20
#define MAX_PAPER_MSG_LENGTH		200
#define MAX_PRESENT_MSG_LENGTH		80



#define B_BUF_INIT()						char tempBuf[MAX_BUFFER_LENGTH];	\
											char *pSendBuf = tempBuf;
#define B_BUF_ADD_VALUE(X)					memcpy(pSendBuf, &(X), sizeof(X)); pSendBuf += sizeof(X);
#define B_BUF_ADD_STRING(X)					memcpy(pSendBuf, (X), ((X).GetLength())); pSendBuf += (X).GetLength();\
											memset(pSendBuf, 0, sizeof(char)); pSendBuf++;
#define B_BUF_ADD_CHARS(X)					strcpy(pSendBuf, (X)); pSendBuf += strlen(X) +1;
#define B_BUF_ADD_ARRAY(X, SIZE)			memcpy(pSendBuf, (X), SIZE); pSendBuf += SIZE;
#define B_BUF_ADD_STRUCTURE(X, STRUCTURE)   memcpy(pSendBuf, (X), sizeof(STRUCTURE)); pSendBuf += sizeof(STRUCTURE);
#define B_BUF_SEND(PACKET_NUM)				TCPClientSend(PACKET_NUM, pSendBuf - tempBuf, tempBuf);



#define B_PACKET_INIT(X)					char *pRecvBuf = (char *)(X);
#define B_PACKET_GET_VALUE(X)				memcpy(&(X), pRecvBuf, sizeof(X)); pRecvBuf += sizeof(X);
#define B_PACKET_GET_STRING(X)				(X) = pRecvBuf; pRecvBuf += (X).GetLength() +1;
#define B_PACKET_GET_CHARS(X)				strcpy((X), pRecvBuf); pRecvBuf += strlen(X) +1;
#define B_PACKET_GET_ARRAY(X, SIZE)			memcpy(X, pRecvBuf, (SIZE)); pRecvBuf += (SIZE);
#define B_PACKET_GET_STRUCTURE(X, STRUCTURE)  memcpy(X, pRecvBuf, sizeof(STRUCTURE)); pRecvBuf += sizeof(STRUCTURE);
#define B_PACKET_DONE(X, LEN)				ASSERT((((char *)pRecvBuf) - ((char *)(X))) == (LEN));


#define B_COM_INIT()					    char tempBuf[MAX_BUFFER_LENGTH];	\
											char *pSendBuf = tempBuf;
#define B_COM_ADD_VALUE(X)					memcpy(pSendBuf, &(X), sizeof(X)); pSendBuf += sizeof(X);
#define B_COM_ADD_STRING(X)					memcpy(pSendBuf, (X), ((X).GetLength())); pSendBuf += (X).GetLength();\
											memset(pSendBuf, 0, sizeof(char)); pSendBuf++;
#define B_COM_ADD_CHARS(X)					strcpy(pSendBuf, (X)); pSendBuf += strlen(X) +1;
#define B_COM_ADD_ARRAY(X, SIZE)			memcpy(pSendBuf, (X), SIZE); pSendBuf += SIZE;
#define B_COM_ADD_STRUCTURE(X, STRUCTURE)   memcpy(pSendBuf, (X), sizeof(STRUCTURE)); pSendBuf += sizeof(STRUCTURE);
#define B_COM_SEND(LAYER, ID)				LAYER->Command( ID, tempBuf, pSendBuf - tempBuf );

#define B_COM_GET_INIT(X)					char *pRecvBuf = (char *)(X);
#define B_COM_GET_VALUE(X)				    memcpy(&(X), pRecvBuf, sizeof(X)); pRecvBuf += sizeof(X);
#define B_COM_GET_STRING(X)				    (X) = pRecvBuf; pRecvBuf += (X).GetLength() +1;
#define B_COM_GET_CHARS(X)				    strcpy((X), pRecvBuf); pRecvBuf += strlen(X) +1;
#define B_COM_GET_ARRAY(X, SIZE)			memcpy(X, pRecvBuf, (SIZE)); pRecvBuf += (SIZE);
#define B_COM_GET_STRUCTURE(X, STRUCTURE)   memcpy(X, pRecvBuf, sizeof(STRUCTURE)); pRecvBuf += sizeof(STRUCTURE);
#define B_COM_DONE(X, LEN)				    ASSERT((((char *)pRecvBuf) - ((char *)(X))) == (LEN));


#define B_P2P_INIT()					    char tempBuf[MAX_BUFFER_LENGTH];	\
											char *pSendBuf = tempBuf;
#define B_P2P_ADD_VALUE(X)					memcpy(pSendBuf, &(X), sizeof(X)); pSendBuf += sizeof(X);
#define B_P2P_ADD_STRING(X)					memcpy(pSendBuf, (X), ((X).GetLength())); pSendBuf += (X).GetLength();\
											memset(pSendBuf, 0, sizeof(char)); pSendBuf++;
#define B_P2P_ADD_CHARS(X)					strcpy(pSendBuf, (X)); pSendBuf += strlen(X) +1;
#define B_P2P_ADD_ARRAY(X, SIZE)			memcpy(pSendBuf, (X), SIZE); pSendBuf += SIZE;
#define B_P2P_ADD_STRUCTURE(X, STRUCTURE)   memcpy(pSendBuf, (X), sizeof(STRUCTURE)); pSendBuf += sizeof(STRUCTURE);
#define B_P2P_BROADCAST(LAYER)				LAYER->BroadcastMessage( (unsigned char*)tempBuf, pSendBuf - tempBuf );
#define B_P2P_SENDHOST(LAYER)				LAYER->SendToHostMessage( (unsigned char*)tempBuf, pSendBuf - tempBuf );

#define B_P2P_GET_INIT(X)					char *pRecvBuf = (char *)(X);
#define B_P2P_GET_VALUE(X)				    memcpy(&(X), pRecvBuf, sizeof(X)); pRecvBuf += sizeof(X);
#define B_P2P_GET_STRING(X)				    (X) = pRecvBuf; pRecvBuf += (X).GetLength() +1;
#define B_P2P_GET_CHARS(X)				    strcpy((X), pRecvBuf); pRecvBuf += strlen(X) +1;
#define B_P2P_GET_ARRAY(X, SIZE)			memcpy(X, pRecvBuf, (SIZE)); pRecvBuf += (SIZE);
#define B_P2P_GET_STRUCTURE(X, STRUCTURE)   memcpy(X, pRecvBuf, sizeof(STRUCTURE)); pRecvBuf += sizeof(STRUCTURE);
#define B_P2P_DONE(X, LEN)				    ASSERT((((char *)pRecvBuf) - ((char *)(X))) == (LEN));


#define C2S_ANTICPGUID_REQ		   6385     // HsGuid Req
#define S2C_ANTICPGUID_ACK		   6386     // HsGuid Ack

#define C2S_SELECT_GAMEMODE_REQ		6205		// 2006.3.6. 창식추가 - CInterfaceLayer_Mode class
#define S2C_SELECT_GAMEMODE_RES		6206		// 2006.3.6. 창식추가 - CInterfaceLayer_Mode class

#define C2S_CHECK_GAME_PLAY_REQ		7069
#define C2S_REQ_USERCERT			1003		// strUkey(char[MAX_UKEY_LENGTH]), strUserID(char[MAX_LOGINID_LENGTH])
#define C2S_REQ_L_USERLIST			3003
#define C2S_FS_GAMESVR_LIST_REQ		6008
#define C2S_FS_GAMESVR_SELECT_REQ	6010
#define C2S_FS_AVATAR_SELECT_REQ	6012
#define C2S_FS_AVATAR_INFO_REQ		6016
#define C2S_FS_USERRECORD_LIST_REQ	6006
#define C2S_REQ_CREATE_ROOM			3005		//RoomInfo(_ROOM_INFO)
#define C2S_REQ_JOIN_ROOM			3007		//uRoomID(UINT)
#define C2S_REQ_ROOMLIST			3001		//nothing
#define C2S_READY_REQ				6022
#define C2S_TEAM_MEMBER_REQ			6018
#define C2S_TEAM_CHANGE_REQ			6020
#define C2S_READY_HOST_RES			6026
#define C2S_SCORE_ADD_REQ			6028
#define C2S_INITIALGAME_RES			6031
#define C2S_CHAT					5001		//strChat(char[MAX_CHAT_LENGTH])
#define C2S_GAME_START_HALFTIME_REQ	6058		// 2006.5.3. 창식 [full]
#define S2C_GAME_START_HALFTIME_RES	6059		// 2006.5.3. 창식 [full]
#define C2S_CHANGE_GAME_MODE_REQ	6032
#define C2S_ROOM_INFO_IN_ROOM_REQ	6034
#define C2S_ENTER_RANKING_REQ		6151
#define C2S_TOTAL_RANKING_REQ		6153
#define C2S_CHANGE_RANK_COMMENT_REQ		6155
#define C2S_EXIT_RANKING_REQ		6159
#define C2S_CREATE_AVATAR_REQ		8036
#define C2S_USER_RANKING_REQ		6157
#define C2S_REQ_EXIT_ROOM			4001
#define C2S_REQ_USERCERT2			1023
#define C2S_ENTER_ITEMPAGE_REQ		6061
#define C2S_EXIT_ITEMPAGE_REQ		6063
#define C2S_USERITEM_LIST_REQ		6065
#define C2S_SHOPITEM_LIST_REQ		6067
#define C2S_AVATAR_SELECT_INITEM_REQ	6071
#define C2S_ITEM_SELECT_REQ			6069
#define C2S_EXIT_ITEMPAGE_REQ		6063
#define C2S_GAME_READY_OK_REQ       6024
#define C2S_SHOPITEM_SELECT_REQ		6079
#define C2S_ENTER_SKILLPAGE_REQ		6101
#define C2S_EXIT_SKILLPAGE_REQ		6103
#define C2S_SKILL_LIST_REQ			6105
#define C2S_BUY_SKILL_REQ			6107
#define C2S_FS_AVATAR_SELECT_REQ	6012
#define C2S_CHANGE_COURT_REQ		6040
#define C2S_GAME_TERMINATED_RES		7064
#define C2S_GAME_TIME_RES           7067        
#define C2S_GOBACK_CHANNEL_PAGE_REQ 6081
#define C2S_USER_INFO_REQ			6038
#define C2S_UDP_RESPONSE_RES		6042
#define C2S_ROOM_MEMBER_REQ			6044
#define C2S_GAMESTART_PAUSE_REQ		6046
#define C2S_RESET_FEATURE_REQ		6073
#define C2S_MAKE_USER_EXIT			4005
#define C2S_INVITE_USER				4003
#define C2S_EXIT_TRAINING_REQ       7101
#define C2S_SET_OPTION_REQ			7103
#define C2S_GAMESTART_FAIL			6052
#define S2C_TCP_CONNECT_READY_REQ	6083
#define C2S_TCP_CONNECT_READY_RES	6084

// 2006.3.22 doo [full]
#define S2C_CHANGE_POSITION_RES		6056
#define C2S_CHANGE_POSITION_REQ		6055

// 2006.4.23. 창식 [full]
#define S2C_CHANGE_TEAM_MEMBER_NUM_RES	7308
#define C2S_CHANGE_TEAM_MEMBER_NUM_REQ	7307

#define S2C_CHANGE_POSITION_SLOTNUM_REQ 6057

#define H2C_AI_CHARACTER            6500
#define H2C_AI_STATEFIX             6501
#define H2C_HOST_CONNECT			0

#define HOST_PROGRESS_GAME          

#define H2C_PG_PLAYSCENE_FULL       6600 // added by findfun. [Full]
#define H2C_PG_PLAYSCENE            6601
#define H2C_PG_STARTGAME            6602
#define H2C_PG_SCORE                6603
#define H2C_PG_QUARTERTIME          6604
#define H2C_PG_COUNTER              6605
#define H2C_PG_VIOLATION            6606
#define H2C_PG_8SECTIME				6616
#define H2C_PG_5SECTIME				6617
#define H2C_PG_BACKCOURT_VIOLATION  6618

#define H2C_PG_QUARTEREND           6607
#define H2C_PG_GAMEEND              6608
#define H2C_PG_GAMEDRAW             6609
#define H2C_PG_SCENECNT             6610 // added by findfun. [Full]
#define H2C_PG_NEXTQUARTERREADY     6611 // added by findfun. [Full]
#define H2C_PG_VIOLATION_8SEC		6614
#define H2C_PG_VIOLATION_5SEC		6615

#define H2C_PG_PLAYWAITING_FULL		6619 // added by findfun. [Full]



//#define C2H_PG_SCENEEND             6701
#define C2H_PG_GOALIN               6702
#define C2H_PG_GOALREQ              6703
#define C2H_PG_GAMEREADY            6704
#define C2H_PG_CONNECTION_CERT      6705
#define H2C_PG_CHARINFO             6706 // added by findfun. [Full]


#define C2H_PG_BACKCOURTVIOLATION   6611 // added by findfun. [Full]
#define C2H_PG_8SECVIOLATION_CANCEL 6612 // added by findfun. [Full]
#define C2H_PG_5SECVIOLATION_CANCEL 6613


// game mode packet.
#define C2S_START_GAMEDARW          7003
#define C2S_PLAY_SCENE_REQ          7004
#define C2S_PLAY_SCENE_END          7006 
#define C2S_TURN_START_EVENT        7008
#define C2S_TURN_END_EVENT          7010 
#define C2S_GAME_RESULT_REQ			7051
#define C2S_DISCONNECTED_REQ        7065
#define C2S_GAME_START_OK_REQ		6085

#define C2S_SHOOT                   7014
#define C2S_REBOUND                 7028
#define C2S_ASSIST                  7030
#define C2S_PICKUP_BALL             7036
#define C2S_STEAL                   7032
#define C2S_BLOCK                   7034




#define C2S_COUNTER_START           7016
#define C2S_QUARTER_END_ACK         7012
#define S2C_QUARTER_START           7001 
#define S2C_PLAY_SCENE_START        7005
#define S2C_TURN_START_EVENT_REQ    7007
#define S2C_TURN_END_EVENT_REQ      7009
#define S2C_TURN_START              7017
#define S2C_TURN_END                7039
#define S2C_GAME_RESULT_RES			7052
#define S2C_THUMBNAIL_RECORD        7043
#define S2C_DRAW_GAME               7045
#define S2C_QUARTER_END_EVENT_REQ   7041
#define S2C_EXIT_TRAINING_RES       7102

#define S2C_QUARTER_END             7011
#define S2C_END_GAME                7013

#define S2C_DISPLAY_COUNTER         7025 

#define S2C_SET_PLAY_READY          7037
#define C2S_CHECK_ALIVE_REQ			6083


// UDP hole punching
#define C2U_PUB_ADDR_REQ			9001
#define H2U_PUB_ADDR_REQ			9001
#define U2C_PUB_ADDR_RES			9002
#define U2H_PUB_ADDR_RES			9002

#define	H2C_CLIENT_OPEN_REQ			9010
#define C2H_CLIENT_OPEN_RES			9011
#define C2H_HOST_OPEN_REQ			9012
#define H2C_HOST_OPEN_RES			9013

//
#define S2C_CHANNEL_TYPE			6251	// 2006.3.13. 창식 - 채널들어갈때 풀코트인지 하프코트인지 다시한번 확인
#define S2C_USERCERT_RESULT			1004

#define C2S_REQ_USERLOGIN			1013
#define S2C_USERLOGIN_RESULT		1014

#define S2C_USERCERT_RESULT2		1024
#define S2C_FS_LOGINSVR_ERROR		6013
#define S2C_FS_GAMESVR_LIST_RES		6007
#define S2C_FS_GAMESVR_SELECT_RES	6009
#define S2C_FS_AVATAR_INFO_RES		6015
#define S2C_FS_USERRECORD_LIST		6005
#define S2C_CREATE_ROOM_RESULT		3006		//ErrorCode(int), RoomInfo(char[sizeof(RoomInfo)])-에러가 있을땐 생략
#define S2C_JOIN_ROOM_RESULT		3008		//ErrorCode(int), RoomInfo(char[sizeof(RoomInfo)])-에러가 있을땐 생략
#define S2C_ROOM_INFO				3002		//OPCode(int), RoomInfo(char[sizeof(RoomInfo)])
#define S2C_READY_RES				6023
#define S2C_TEAM_MEMBER_RES			6017
#define S2C_READY_HOST_REQ			6027
#define S2C_STARTGAME_REQ			6025 // <-- C2S_INITIALGAME_RES
#define S2C_CONNECT_HOST_REQ		6037
#define S2C_SCORE_ADD_RES			6029
#define S2C_INITIALGAME_REQ			6030
#define S2C_CHAT					5002		//strSenderID(char[MAX_LOGINID_LENGTH]), strChat(char[MAX_CHAT_LENGTH])
#define S2C_ROOM_INFO_IN_ROOM		4010
#define S2C_CHANGE_GAME_MODE_RES	6033
#define S2C_ENTER_RANKING_RES		6152
#define S2C_TOTAL_RANKING_RES		6154
#define S2C_EXIT_RANKING_RES		6160
#define S2C_CREATE_AVATAR_RES		8037 
#define S2C_USER_RANKING_RES		6158
#define S2C_EXIT_ROOM_RESULT		4002
#define S2C_ENTER_ITEMPAGE_RES		6062
#define S2C_EXIT_ITEMPAGE_RES		6064
#define S2C_USERITEM_LIST_RES		6066
#define S2C_MONEY_CHANGE_RES		6077
#define S2C_SHOPITEM_LIST_RES		6068
#define S2C_AVATAR_FEATURE_RES		6071
#define S2C_ITEM_SELECT_RES			6070
#define S2C_LOADGAME_REQ			6093//6087
#define S2C_EXIT_ITEMPAGE_RES		6064
#define S2C_L_USER_INFO				3004
#define S2C_ATTENTION_PLAYER		6036
#define S2C_SHOPITEM_SELECT_RES		6080
#define S2C_ENTER_SKILLPAGE_RES		6102
#define S2C_EXIT_SKILLPAGE_RES		6104
#define S2C_SKILL_LIST_RES			6106
#define S2C_BUY_SKILL_RES			6108
#define S2C_MONEY_CHANGE_RES		6077
#define S2C_STAT_CHANGE_REQ			6110
#define S2C_FS_AVATAR_SELECT_RES	6011
#define S2C_CHANGE_RANK_COMMENT_RES	6156
#define S2C_CHANGE_COURT_RES		6041
#define S2C_GAME_TERMINATED_REQ		7063
#define S2C_GOBACK_CHANNEL_PAGE_RES	6082
// 룸 유니폼 관련 2005.08.12 doo
#define S2C_UNIFORM_ENABLE			6087
#define C2S_SELECT_UNIFORM_REQ		6089
#define S2S_SELECT_UNIFORM_RES		6090

// Lobby에서 클럽간 채팅할때 2005.0812 doo
#define C2S_SELECT_CHAT_TAB_REQ		6091

#define S2C_USER_INFO_RES			6039
#define	S2C_UDP_RESPONSE_REQ		6043
#define S2C_ROOM_MEMBER_RES			6045
#define S2C_MAKE_USER_EXIT			4006
#define S2C_GAMESTART_PAUSE_REQ		6047
#define S2C_INVITE_USER				3012
#define S2C_NOTICE					5202
#define S2C_POSITION_SELECT_REQ		7201
#define C2S_POSITION_SELECT_RES		7202
#define C2S_USER_SKILL_INVENTORY_REQ	6113
#define S2C_USER_SKILL_INVENTORY_RES	6114
#define C2S_USER_SKILL_SLOT_REQ			6115
#define S2C_USER_SKILL_SLOT_RES			6116
#define C2S_INSERT_TO_SLOT_REQ			6117
#define C2S_INSERT_TO_INVENTORY_REQ		6119
#define S2C_INSERT_TO_SLOT_RES			6118
#define S2C_INSERT_TO_INVENTORY_RES		6120
#define S2C_USER_IPADDRESS_REQ		6049
#define C2S_USER_IPADDRESS_RES		6048
#define C2S_ROOM_IPADDRESS_RES		6050
#define C2S_FS_AVATAR_DELETE_REQ	8038
#define S2C_FS_AVATAR_DELETE_RES	8039
#define C2S_WAIT_TEAM_LIST_REQ		8001
#define S2C_WAIT_TEAM_LIST_RES		8002
#define C2S_CREATE_TEAM_REQ			8019
#define S2C_CREATE_TEAM_RES			8020
#define S2C_ENTER_WAIT_TEAM_RES		8006
#define C2S_ENTER_WAIT_TEAM_REQ		8005
#define S2C_EXIT_WAIT_TEAM_RES		8008
#define C2S_EXIT_WAIT_TEAM_REQ		8007
#define C2S_READY_TEAM_LIST_REQ		8003
#define S2C_READY_TEAM_LIST_RES		8004
#define C2S_TEAMINFO_IN_TEAM_REQ	8023
#define S2C_TEAMINFO_IN_TEAM_RES	8024
#define C2S_REG_TEAM_REQ			8013
#define S2C_REG_TEAM_RES			8014
#define S2C_GOTO_TEAM_MODE_REQ		8017
#define C2S_ENTER_READY_TEAM_REQ	8009
#define S2C_ENTER_READY_TEAM_RES	8010
#define C2S_CANCEL_TEAM_MATCH_REQ	8011
#define C2S_REQ_L_USERLIST			3003
#define C2S_EXIT_USERLIST			7105
#define C2S_CHANGE_ROOM_PASS_REQ	6053
#define S2C_TEAM_INFO_IN_ROOM		7301
#define C2S_TEAM_INFO_IN_ROOM_REQ	7302
#define C2S_CHANGE_TEAM_INFO_REQ	8025
#define C2S_LOADING_PROGRESS_SND	7303
#define S2C_LOADING_PROGRESS_RES	7304
#define S2C_CANCEL_TEAM_MATCH_RES	8012
#define S2C_CHANGE_ROOM_PASS_RES	6054
#define S2C_CHECK_EMPTYSLOT_RES		8041
#define C2S_CHECK_EMPTYSLOT_REQ		8040
#define C2S_CHARACTER_SLOT_INFO_REQ 6201
#define C2S_CASH_INFO_REQ			6078

#define C2S_CLUB_TEAM_LIST_REQ		8029

#define C2S_REQUEST_TEAM_MATCH_REQ  8027
#define S2C_REQUEST_TEAM_MATCH_RES	8028

#define C2S_QUICK_ROOM_INFO_REQ		7107
#define S2C_QUICK_ROOM_INFO_RES		7108

#define S2C_PAPER_LIST_RES			6301
#define C2S_PAPER_INFO_REQ			6305
#define S2C_PAPER_INFO_RES			6306
#define C2S_SEND_PAPER_REQ			6310
#define S2C_SEND_PAPER_RES			6311
#define S2C_RECV_PAPER_RES			6314

#define S2C_PRESENT_LIST_RES		6302
#define C2S_PRESENT_INFO_REQ		6307
#define S2C_PRESENT_INFO_RES		6308
#define C2S_ACCEPT_PRESENT_REQ		6309
#define S2C_RECV_PRESENT_RES		6315

#define C2S_DEL_PAPER_REQ			6316
#define S2C_DEL_PAPER_RES			6317

#define S2C_FRIEND_LIST_RES			6300
#define C2S_MSG_TO_ALLFRIEND_REQ	6320
#define C2S_MSG_TO_FRIEND_REQ		6321
#define S2C_MSG_AT_FRIEND_RES		6322
#define C2S_ADD_FRIEND_REQ			6330
#define S2C_ADD_FRIEND_RES			6331
#define C2S_DEL_FRIEND_REQ			6335
#define S2C_DEL_FRIEND_RES			6336

#define S2C_INVITE_RESULT			4014

#define S2C_USER_STATUS_UPDATE_RES	6340

#define S2C_SET_OPTION_LIST			7110

#define S2C_ACCEPT_PRESENT_RESULT   6341
#define S2C_GAME_BONUS_NOTICE_REQ	6086

#define S2C_OBSERVER_LOG_RES		7070


#define C2S_ENTER_CLUE_REQ			6411
#define S2C_ENTER_CLUE_RES			6412

#define C2S_EXIT_CLUE_REQ			6413
#define S2C_EXIT_CLUE_RES			6414

#define S2C_CLUB_MEMBER_LIST		6420	// 내가 보는 멤버 리스트 (명명 미스로 헷갈리네요 ^^;;)
#define S2C_CLUB_MEMBER_UPDATE		6421
#define S2C_CLUB_MYADMINLEV_UPDATE	6422
#define S2C_CLUB_MEMBER_DEL		6423

#define C2S_CLUB_MEMBER_REQ		6424	// 일반인들이 볼 수 있는 멤버 리스트 
#define S2C_CLUB_MEMBER_RES		6425

#define C2S_CLUB_ADMIN_MEMBER_REQ	6426	// 권한 설정을 멤버 리스트 요청
#define S2C_CLUB_ADMIN_MEMBER_RES	6427		

#define C2S_CLUB_MEMBER_ADMIN_UPDATE	6428	// 멤버 권한 업데이트 
#define S2C_CLUB_MEMBER_ADMIN_UPDATE	6429

#define C2S_CLUB_LIST_REQ			6440
#define S2C_CLUB_LIST_RES			6441

#define C2S_CLUB_PR_LIST_REQ		6442
#define S2C_CLUB_PR_LIST_RES		6443
#define C2S_CLUB_ADD_PR			6444	// 답변이 없는 이유는 client에서 실패 체크 가능하고 성공해도 보여 주는 게 없음

#define C2S_CLUB_SINFO_REQ			6445
#define S2C_CLUB_SINFO_RES			6446

#define C2S_CLUB_SINFO_MODIFY_REQ		6447
#define S2C_CLUB_SINFO_MODIFY_RES		6448

#define C2S_CLUB_CREATE_REQ		6450	
#define S2C_CLUB_CREATE_RES		6451

#define C2S_CLUB_DESTROY_REQ		6452
#define S2C_CLUB_DESTROY_RES		6453

#define C2S_CLUB_JOIN_REQ			6454	
#define S2C_CLUB_JOIN_RES			6455

#define C2S_CLUB_BREAK_REQ			6456
#define S2C_CLUB_BREAK_RES			6457

#define C2S_CLUB_NOTICE_REQ		6460
#define S2C_CLUB_NOTICE_RES		6461
#define C2S_CLUB_ADMIN_NOTICE_REQ	6462
#define S2C_CLUB_ADD_NOTICE_RES		6463

#define C2S_CLUB_LINENOTICE_REQ		6470
#define S2C_CLUB_LINENOTICE_RES		6471
#define C2S_CLUB_ADMIN_LINENOTICE_REQ	6472
#define S2C_CLUB_ADD_LINENOTICE_RES	6473

#define C2S_CLUB_UNIFORM_LIST_REQ		6480
#define S2C_CLUB_UNIFORM_LIST_RES		6481
#define C2S_CLUB_ADD_MARK_REQ			6490
#define S2C_CLUB_ADD_MARK_RES			6491
#define C2S_CLUB_ADD_MARK_COMPLETE		6492
#define S2C_CLUB_MARK_UPDATE			6493

#define C2S_CLUB_UNIFORM_USING_REQ		6482
#define S2C_CLUB_UNIFORM_USING_RES		6483
#define C2S_CLUB_UNIFORM_USE_TRY_REQ	6484
#define S2C_CLUB_UNIFORM_USE_TRY_RES	6485
#define S2C_CLUB_RANK_LIST_RES			6162
#define C2S_CLUB_RANK_LIST_REQ			6161
#define S2C_CLUB_RANK_RES				6164
#define C2S_CLUB_RANK_REQ				6163

// 2006.6.5. 창식
#define C2S_UNIFORM_LIST_REQ			6121
#define S2C_UNIFORM_LIST_RES			6122
#define C2S_SET_USE_UNIFORM_REQ			6123
#define S2C_SET_USE_UNIFORM_RES			6124

// 2006.7.7 창식 [tournament]
#define C2S_NEXT_TM_ROUND_INFO_REQ		11000
#define S2C_NEXT_TM_ROUND_INFO_RES		11001
#define C2S_CREATE_TM_TEAM_REQ			11002
#define S2C_CREATE_TM_TEAM_RES			11003
#define C2S_REG_TMTEAM_REQ				11004
#define S2C_REG_TMTEAM_RES				11005
#define C2S_READY_TM_LIST_REQ			11006
#define S2C_READY_TM_LIST_RES			11007
#define C2S_ENTER_TM_REQ				11008
#define S2C_ENTER_TM_RES				11009
#define C2S_AUTOENTER_TM_REQ			11010
#define S2C_AUTOENTER_TM_RES			11011
#define C2S_MATCHLIST_TM_REQ			11012
#define S2C_MATCHLIST_TM_RES			11013
#define C2S_EXIT_TM_REQ					11014
#define S2C_EXIT_TM_RES					11015
#define C2S_EXIT_CONDITION_TM_REQ		11024
#define S2C_EXIT_CONDITION_TM_RES		11025
#define C2S_CHAT_TM						11018
#define S2C_CHAT_TM						11019
#define S2C_READY_COUNT_TM				11021
#define S2C_TM_CANCEL_REQ				11027
#define S2C_TM_STATE_MSG_REQ			11029
#define C2S_TM_MYTEAM_INFO_REQ			11034
#define S2C_TM_MYTEAM_INFO_RES			11035
#define S2C_NO_TICKET_TM				11037
#define S2C_END_TM						11032
#define S2C_EXIT_MATCHROOM_TM			11039




#define S2C_GAME_START_HALFTIME_REQ     6059 // added by findfun. [Full]
#define C2S_GAME_START_HALFTIME_REQ     6058 //added by findfun.  [Full]
#define S2C_GAME_START_HALFTIME_NOW_REQ 6060 // added by findfun. [Full]

/*********************************************
 * CP 연동 
*/
#define S2C_ANTICPSVR_REQ				6381	//	BYTE  48
#define C2S_ANTICPSVR_ACK				6382	//	BYTE  24
#define S2C_ANTICPSVR_RES		        6383    //  DWORD


// 에러코드 정의
#define ERROR_ANTICPSVR_BASECODE						0x0001C000
// 핵쉴드 비정상 동작
#define ERROR_ANTICPSVR_ANALACKMSG_HSHIELD_ERROR 		ERROR_ANTICPSVR_BASECODE + 0x40
// 비정상 응답 메세지
#define ERROR_ANTICPSVR_ANALACKMSG_PACKET_ERROR 		ERROR_ANTICPSVR_BASECODE + 0x41
// 파일 무결성 에러.
#define ERROR_ANTICPSVR_ANALACKMSG_FILE_ERROR			ERROR_ANTICPSVR_BASECODE + 0x42
// 메모리 변조 감지.
#define ERROR_ANTICPSVR_ANALACKMSG_MEM_ERROR			ERROR_ANTICPSVR_BASECODE + 0x43

#endif


















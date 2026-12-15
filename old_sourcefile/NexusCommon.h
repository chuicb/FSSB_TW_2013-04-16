#ifndef _NEXUS_COMMON_H__
#define _NEXUS_COMMON_H__
//////////////////////////////////////////////////////////////
// Include StdLib											//
//////////////////////////////////////////////////////////////
//#include "Common.h"
#include <string>
#include <list>
#include <map> 
#include "STLWarning.h"
# pragma warning ( disable : 4786) 

using namespace std; 
 
///////////////////////////////////////////////////////////////
// class													 //
///////////////////////////////////////////////////////////////
class CBaseClient; 
class CNexusServer;
class CUser;
class CNexusTimerThread; 
class CPacketComposer; 

class CRoom; 
class CRoomManager; 
class CLobby; 
class CChannel; 

class CNexusODBC; 
class CLoginClient;
/////////////////////////////////////////////////////////////////
// Define													   //
/////////////////////////////////////////////////////////////////
#ifdef _ID128
#define MAX_LOGINID_LENGTH				128
#define MAX_GAMEID_LENGTH				128

#else
#define MAX_LOGINID_LENGTH				14
#define MAX_GAMEID_LENGTH				14

#endif

#define MAX_GAME_NAME					40
#define MAX_PASSWORD_LENGTH				8
#define	MAX_UKEY_LENGTH					36
#define MAX_GAMEID_COUNT_PER_LOGINID	3

#define MAX_CHANNEL_NAME_LENGTH	32
#define MAX_ROOM_NAME_LENGTH	32
#define MAX_ROOM_PASS_LENGTH	16
#define MAX_CHAT_LENGTH			72
#define MAX_VERSION_LENGTH		20

#define MAX_NOTICE_TITLE_LENGTH		20
#define MAX_NOTICE_CONTENT_LENGTH	100

#define ROOM_INFO_SIZE				128
#define USER_INFO_SIZE				1024

#define AVATAR_INFO_LENGTH			15

#define MAX_GUILDNAME_LENGTH		40
#define MAX_GUILDCATEGORY_LENGTH	20

#define MAX_IPADDRESS_LENGTH		15
#define MAX_SERVERGROUPNAME_LENGTH	35

#define MAX_ROOM_USERNUM			8

#define MAX_RAW_AVATAR_INFO_LENGTH	1024
#define AVATAR_LAYER_INFO_LENGTH	9
#define ENCODED_AVATAR_LAYER_LENGTH	4

//sclee
#define USERLIST_PER_PAGE			50
//sclee end

// 로그인시 접속지역, 웹포인트 가져올때 코드, 설명
#define MAX_CONNECT_AREA_LENGTH 10
#define MAX_POINT_DESCCODE_LENGTH 20
#define MAX_POINT_DESCRIPTION_LENGTH 100

////////////////////////////////////////////////
// For Report Bad User
#define MAX_REASON_LENGTH			100
#define MAX_HISTORY_LENGTH			2048
////////////////////////////////////////////////

#ifndef SAFE_DELETE
	#define SAFE_DELETE(p)       { if(p) { delete (p);     (p)=NULL; } }
#endif
#ifndef SAFE_DELETE_ARRAY
	#define SAFE_DELETE_ARRAY(p) { if(p) { delete[] (p);   (p)=NULL; } }
#endif
#ifndef SAFE_RELEASE
	#define SAFE_RELEASE(p)      { if(p) { (p)->Release(); (p)=NULL; } }
#endif

//#define LOG(X)					{ g_LogManager.WriteLogToFile(X); }
#define WLOG(X)					{ g_LogManager.WriteLogToFile(X); }
#define ERRRO_LOG(X)			{ g_LogManager.WriteLog(X);}

////////////////////////////////////////////////////////////////////
// Struct														  //
////////////////////////////////////////////////////////////////////
#include "NexusStruct.h"

////////////////////////////////////////////////////////////////////
// Standard Lib 
////////////////////////////////////////////////////////////////////
typedef map<string, CUser*>	UserMap;
typedef UserMap::iterator mPosition;

typedef	list<char*> UserIDList;
typedef UserIDList::iterator lPosition;



////////////////////////////////////////////////////////////////////
// Packet														  //
////////////////////////////////////////////////////////////////////
#define	OP0_CLEAN					0
#define OP1_CREATE					1
#define OP2_UPDATE					2
#define	OP3_REMOVE					3
#define OP4_END						4
#define OP5_ERROR					5


#define C2S_REQ_CHECK_VERSION		1001		// iGameType(int),strVersion(char[MAX_VERSION_LENGTH])
#define S2C_CHECK_VERSION_RESULT	1002		// ErrorCode(int)

#define C2S_REQ_USERCERT			1003		// strUserID(char[MAX_LOGINID_LENGTH]), strUkey(char[MAX_UKEY_LENGTH])
#define S2C_USERCERT_RESULT			1004		// ErrorCode(int), strUkey(char[MAX_UKEY_LENGTH])

#define C2S_REQ_USERCERT2			1023		// strUserID1(char[MAX_LOGINID_LENGTH]), strUkey1(char[MAX_UKEY_LENGTH]), strUserID2(char[MAX_LOGINID_LENGTH]), strUkey2(char[MAX_UKEY_LENGTH])
#define S2C_USERCERT2_RESULT		1024		// ErrorCode(int), strUkey1(char[MAX_UKEY_LENGTH]), strUkey2(char[MAX_UKEY_LENGTH])-에러가 있을땐 ErrorCode만..

#define C2S_REQ_LOGIN				1005		// strUserID(char[MAX_LOGINID_LENGTH]), strPassword(char[MAX_PASSWORD_LENGTH])
#define S2C_LOGIN_RESULT			1006		// ErrorCode(int), strUkey(char[MAX_UKEY_LENGTH])-에러가 있을땐 생략

#define C2S_REQ_SERVER_IPPORT		1100		// ServerIdx
#define S2C_GAMESERVER_IPPORT		1101	

#define C2S_REQ_POWERUSER			1200		// PowerUser ID[14] / Option / Para
#define S2C_POWERUSER_RESULT		1201	

#define S2C_NOTIFY_MESSAGE			1301		
//////////////////////////////////////////////

#define C2S_REQ_CHOOSE_CHANNEL		2001		// uChannelID(int)
#define S2C_CHOOSE_CHANNEL_RESULT	2002		// ErrorCode(int)

#define C2S_REQ_CHANNEL_LIST		2003		// nothing
#define S2C_CHANNEL_INFO			2004		// OPCode(int), uChannelID(UINT), uUserCount(UINT), uMaxUserNum(UINT), iUpperCondition(int), iLowerCondition(int), strChannelName[MAX_CHANNEL_NAME_LENGTH]

//////////////////////////////////////////////

#define C2S_REQ_ROOMLIST			3001		//nothing
#define S2C_ROOM_INFO				3002		//OPCode(int), RoomInfo(char[sizeof(RoomInfo)])

#define C2S_REQ_L_USERLIST			3003		//nothing
#define S2C_L_USER_INFO				3004		//OPCode(int), UserInfo(char[sizeof(UserInfo)])

#define C2S_REQ_CREATE_ROOM			3005		//RoomInfo(_ROOM_INFO)
#define S2C_CREATE_ROOM_RESULT		3006		//ErrorCode(int)

#define C2S_REQ_JOIN_ROOM			3007		//uRoomID(UINT)
#define S2C_JOIN_ROOM_RESULT		3008		//ErrorCode(int)

#define C2S_REQ_QUICK_JOIN			3009		//nothing

#define C2S_REJECT_INVITE			3011		//strUserID(char[MAX_LOGINID_LENGTH]), strChat(char[MAX_CHAT_LENGTH])
#define S2C_INVITE_USER				3012		//strSenderID(char[MAX_LOGINID_LENGTH]), uRoomID(UINT), strRoomName(char[MAX_ROOM_NAME_LENGTH]),strChat(char[MAX_CHAT_LENGTH])

#define C2S_REQ_EXIT_CHANNEL		3013		//nothing
#define S2C_EXIT_CHANNEL_RESULT		3014		//ErrorCode(int)

/////////////////////////////////////////////

#define C2S_REQ_EXIT_ROOM			4001		//nothing
#define S2C_EXIT_ROOM_RESULT		4002		//ErrorCode(int)

#define C2S_INVITE_USER				4003		//strUserID(char[MAX_LOGINID_LENGTH]), strChat(char[MAX_CHAT_LENGTH])
#define S2C_REJECT_INVITE			4004		//strSenderID(char[MAX_LOGINID_LENGTH]), strChat(char[MAX_CHAT_LENGTH])

#define S2C_INVITE_RESULT			4014		//iResult(int), strUserID(char[MAX_LOGINID_LENGTH])

#define C2S_MAKE_USER_EXIT			4005		//strUserID(char[MAX_LOGINID_LENGTH])
#define S2C_MAKE_USER_EXIT			4006		//strUserID(char[MAX_LOGINID_LENGTH])

//#define C2S_MAKE_USER_EXIT2			4025		//strUserID(char[MAX_LOGINID_LENGTH])
#define S2C_MAKE_USER_EXIT2			4026		//strUserID1(char[MAX_LOGINID_LENGTH]), strUserID2(char[MAX_LOGINID_LENGTH])

#define C2S_REQ_RUSERLIST			4007		//nothing
#define S2C_R_USER_INFO				4008		//OPCode(int), UserInfo[sizeof(UserInfo)]

#define C2S_CHANGE_ROOM_INFO		4009		//RoomInfo(char[sizeof(RoomInfo)])

// 방 만들거나 조인 했을때 방 정보를 방에서 보내는 패킷 번호로 보낸다. (클라이언트에서 처리하기 쉽도록)
#define S2C_ROOM_INFO_IN_ROOM		4010		//RoomInfo(char[sizeof(RoomInfo)])			

#define C2S_REQ_INVITE_USERLIST		4011		//nothing
#define S2C_INVITE_USER_INFO		4012		//OPCode(int), UserInfo(char[sizeof(UserInfo)])

#define C2S_REQ_USER_DETAIL			5101		//szUserID(char[MAX_LOGINID_LENGTH])
#define S2C_USER_DETAIL_RESULT		5102		//struct UserInfo(szUserID, iGender,iGrade,uAge,uWinCount,uLoseCount,uPoint,szProfile[MAX_PROFILE_LENGTH+1])

/////////////////////////////////////////////

#define C2S_CHAT					5001		//strlen(strChat), strChat(char[MAX_CHAT_LENGTH])
#define S2C_CHAT					5002		//strSenderID(char[MAX_LOGINID_LENGTH]), strlen(strChat), strChat(char[MAX_CHAT_LENGTH])

//#define C2S_CHAT2					5021		//strlen(strChat), strChat(char[MAX_CHAT_LENGTH])
#define S2C_CHAT2					5022		//strSenderID1(char[MAX_LOGINID_LENGTH]), strSenderID2(char[MAX_LOGINID_LENGTH]), strlen(strChat), strChat(char[MAX_CHAT_LENGTH])

#define C2S_WHISPER					5003		//strUserID(char[MAX_LOGINID_LENGTH]), strChat(char[MAX_CHAT_LENGTH])
#define S2C_WHISPER					5004		//strSenderID(char[MAX_LOGINID_LENGTH]), strChat(char[MAX_CHAT_LENGTH])

//#define C2S_WHISPER2				5023		//strUserID(char[MAX_LOGINID_LENGTH]), strChat(char[MAX_CHAT_LENGTH])
#define S2C_WHISPER2				5024		//strSenderID1(char[MAX_LOGINID_LENGTH]), strSenderID2(char[MAX_LOGINID_LENGTH]), strChat(char[MAX_CHAT_LENGTH])

#define	S2C_WISPSER_RESULT			5008		//iResult(int), strUserID(char[MAX_LOGINID_LENGTH]), strChat(char[MAX_CHAT_LENGTH])

#define C2S_REQ_FIND_USER			5005		//strUserID(char[MAX_LOGINID_LENGTH])
#define S2C_FIND_USER_RESULT		5006		//strUserID(char[MAX_LOGINID_LENGTH]), iUserStatus(int), strChannelName(char[MAX_CHANNEL_NAME_LENGTH]), iRoomID(int), strRoomName(char[MAX_ROOM_NAME_LENGTH])

#define C2S_REQ_FRIEND_LIST			5009		//nothing
#define S2C_FRIEND_INFO				5010		//OPCode(int), strUserID(char[MAX_LOGINID_LENGTH]), iStatus(int), {strChannelName(char[MAX_CHANNEL_NAME_LENGTH]), iRoomID(int), bGender(short), sGrade(short), strAvatarInfo(char[AVATAR_INFO_LENGTH]), uWinCount(UINT), iPoint(int)}

#define C2S_REPORT_BADUSER			5011		//UserID(char[MAX_LOGINID_LENGTH]), pUserID(char[MAX_LOGINID_LENGTH]), sReasonSize(short), Reason(char[sReasonSize]), sHistorysize(short), ChatHistory(char[sHistorysize])
#define S2C_REPORT_BADUSER_RESULT	5012		//ErrorCode(int)		

#define S2C_MY_DETAIL_INFO			5106		//SUserInfo

#define S2C_NOTICE					5202		//iNoticeTime(int), strNoticeTitle(char[MAX_NOTICE_TITLE_LENGTH]) , strNoticeContent(char[MAX_NOTICE_CONTENT_LENGTH])




// For P2P

#define	S2C_REQUIRE_UDP_PACKET	32100
#define C2S_UDP_DATA			32101
#define S2C_ADD_UDP_PEER		32102

#define C2S_ADD_UDP_PEER_FAIL	32103
#define S2C_REMOVE_PEER			32104

#define C2S_P2P_READY			32105
#define S2C_P2P_All_READY		32106

#define C2S_START_P2P			32107
#define	S2C_END_P2P				32108

#define S2C_REMOVEALL_PEER		32110

#define EVENT_CHECK_RCV_P2PDATA		10000
#define EVENT_CHECK_P2P_READY		10001

	
//ErrorCode
#define NO_WAITROOM					-10
// DSN
#define LOGINDB_DSN					"UserDB"
#define LOGINDB_ID					"gk_gameApp"
#define LOGINDB_PW					"kissme"

//#ifndef FOR_RRSERVER
//	#define DB_DSN					"MiniMatchDB"
//	#define DB_ID					"MMServer"
//	#define DB_PW					"MMPass"
//#else 
//	#define DB_DSN					"LoginDB"
//	#define	DB_ID					"maker"
//	#define DB_PW					"mobile"
//#endif 
#define NET_TIME_OUT				1000*60*10
#define LOCK_TIME_OUT				1000*20

#define LOCK_CRITICAL_SECTION		// Critical Section 을 쓴다.
#ifdef LOCK_CRITICAL_SECTION 
#define LOCK_RESOURCE(X)	 	CLockCritical	X;

#else
#define LOCK_RESOURCE(X)		CLockEvent		X;		
#endif

#undef TIMER_THREAD_LOG
#ifdef TIMER_THREAD_LOG
#define LOGTIMEREVENT(X)		{g_LogMananger.WriteLogToFile(X); }; 
#else 
#define LOGTIMEREVENT(X)
#endif

#endif 


#ifndef _FSLOGINCOMMON_H
#define _FSLOGINCOMMON_H

#include "FSCommon.h"




///////////// Free Style Packet  /////////////////////



//#define S2C_FS_USERRECORD_UPDATE 6001
//#define FS_USERRECORD_UPDATE_OP_INSERT	1
//#define FS_USERRECORD_UPDATE_OP_UPDATE	2
//#define FS_USERRECORD_UPDATE_OP_DELETE	3 

#define S2C_CHANGE_LOBBY_RES	6003	
#define C2S_CHANGE_LOBBY_REQ	6004


//#define S2C_FS_USERRECORD_LIST		6005
//#define C2S_FS_USERRECORD_LIST_REQ	6006

#define S2C_FS_AVATAR_SELECT_RES	6011
#define C2S_FS_AVATAR_SELECT_REQ	6012
#define FS_AVATAR_SELECT_OP_CREATE	1
#define FS_AVATAR_SELECT_OP_DELETE	2
#define FS_AVATAR_SELECT_OP_UPDATE	3
#define FA_AVATAR_SELECT_OP_CLEAR	4


#define S2C_FS_LOGINSVR_ERROR		6013
#define FS_ERRORCODE_AVATAR_NOT_EXIST	1


#define C2S_FS_CLUBMEMBER_CNT		6020
#define S2C_FS_CLUBMEMBER_CNT		6021


//#define S2C_FS_AVATAR_INFO_RES		6015
//#define C2S_FS_AVATAR_INFO_REQ		6016

#define C2S_CASH_INFO_REQ			6078

#define C2S_LOGOUT_REQ				6081
#define S2C_LOGOUT_RES				6082



#define C2S_FS_AVATAR_CREATE_REQ	8036
#define S2C_FS_AVATAR_CREATE_RES	8037
#define C2S_FS_AVATAR_DELETE_REQ	8038
#define S2C_FS_AVATAR_DELETE_RES	8039

#define C2S_CHECK_EMPTY_SLOT_REQ	8040
#define S2C_CHECK_EMPTY_SLOT_RES	8041


#define C2S_CHARACTER_SLOT_INFO_REQ		6201
#define S2C_CHARACTER_SLOT_INFO_RES		6202

#define C2S_BUY_CHARACTER_SLOT_REQ		6203
#define S2C_BUY_CHARACTER_SLOT_RES		6204



#define S2C_SHOPITEM_SELECT_RES		6080  // GameCommon俊档 乐澜 
#define C2S_ITEM_SELECT_REQ			6069  // GameCommon俊档 乐澜 
#define S2C_MONEY_CHANGE_RES		6077  // GameCommon俊档 乐澜 
#define S2C_ITEM_SELECT_RES			6070  // GameCommon俊档 乐澜 


#define S2C_SET_OPTION_LIST			7110  // GameCommon俊档 乐澜.  可记 傈价 BYTE opt[];  opt[OPTION_TYPE_INVITE], ....
#define MAX_OPTION_LIST			8

// Added by NIY - 2006.08.28
// 烹钦 吝汗 ID Check
#define C2S_GET_DUPLICATION_GAMEID_REQ	8100
#define S2C_GET_DUPLICATION_GAMEID_RES	8101

#define C2S_CHECK_DUPLICATION_GAMEID_REQ	8102
#define S2C_CHECK_DUPLICATION_GAMEID_RES	8103

#define C2S_SET_DUPLICATION_GAMEID_REQ	8104
#define S2C_SET_DUPLICATION_GAMEID_RES	8105

#define C2S_NOTICE_REQ					5201


///////
const int	C2S_SELECT_GAMEMODE_REQ	 = 	6205;
const int	S2C_SELECT_GAMEMODE_RES  =	6206;


const int	S2C_CHANNEL_LIST		 =	6207;


///////////// Free Style Struct  /////////////////////




typedef struct SCharacterSlotInfo
{

	int iItemCode;
	//char szItemName[MAX_ITEMNAME_LENGTH+1];	//2005.7.5 Sync With TT
	//char szComment[MAX_ITEMCOMMENT_LENGTH+1];	//2005.7.5 Sync With TT
	int iLvCondition;
	int iPrice;
	int iPriceType;	 ///// 2006 06 22 眠啊 sclee   某腐磐 浇吩档 器牢飘备概啊 啊瓷窍霸 凳
	int iPropertyType;
	int iBonusPoint;
	int iContentsCode;

	SCharacterSlotInfo()
	{
		//memset( szItemName , 0 , sizeof(char) * (MAX_ITEMNAME_LENGTH+1) );	//2005.7.5 Sync With TT
		//memset( szComment , 0 , sizeof(char) * (MAX_ITEMCOMMENT_LENGTH+1) );	//2005.7.5 Sync With TT

	}

}SCharacterSlotInfo;

// Added by NIY - 2006.08.28
// 焊蜡茄 某腐磐 沥焊
typedef struct _SFSGameIDInfo
{
	BYTE	bCamp;		// 0 : 归龋 , 1 : 没锋
	int		iGameIDIndex;
	char	szGameID[MAX_USERID_LENGTH];
	int		iLevel;
	int		iPosition;	
}SFSGameIDInfo;

enum GameCourtMode
{
	HALF_COURT = 0,
	FULL_COURT
};



#endif
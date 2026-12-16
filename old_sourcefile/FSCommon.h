#ifndef _FSCOMMON_H
#define _FSCOMMON_H


////////////// str length or num ///////////////////////

/// login
#define MAX_USERID_LENGTH		14
#define MAX_PASSWORD_LENGTH		8
#define MAX_USERKEY_LENGTH		32
#define MAX_LOGINKEY_LENGTH		36
#define MAX_GAMEKEY_LENGTH		16
#define GAMEKEY			"A187FC0631150D53"
#define MAX_PATCHSTRING_LENGTH		32

#define MAX_SSN1_LENGTH			6
#define MAX_SSN2_LENGTH			7


#define MAX_LOGINTIME_LENGTH	20

#define MAX_ENCODED_VERSION_LENGTH	36		// 2005. 5. 9.  


/// chat
#define MAX_CHATBUFF_LENGTH			256


/// config
#define MAX_DBCONFIG_PARAM_NUM	5
#define MAX_GAMEMODE_PARAM_NUM	5


/// shouter tool
#define MAX_OPERATORID_LENGTH   10
#define MAX_OPERATORPASSWORD_LENGTH 12



/// channel
#define CHANNEL_TYPE_ROOKIE		0
#define CHANNEL_TYPE_MAJOR		1
#define CHANNEL_TYPE_ALLSTAR	2
#define CHANNEL_TYPE_FREE		3

#define NET_CLIENT_TIME_OUT		1000*60*10

//// item

#define MAX_BILL_DESCRIPTION_LENGTH	40

///////////////////// Config Variable ////////

#define CFGCODE_STAT_CENTER		1
#define CFGCODE_STAT_FOWARD		2
#define CFGCODE_STAT_GUARD		3
#define CFGCODE_STAT_POWER_FOWARD	4
#define CFGCODE_STAT_SMALL_FOWARD	5
#define CFGCODE_STAT_POINT_GUARD	6
#define CFGCODE_STAT_SHOOT_GUARD	7


#define CFGCODE_AVATAR_MODEL	8

#define CFGCODE_AVATAR_FACE		9


#define CFGCODE_AVATAR_HEIGHT_SEX	10
#define CFGCODE_AVATAR_HEIGHT_POSITION		11

#define CFGCODE_AVATARMODEL1_HAIRSTYLE		12
#define CFGCODE_AVATARMODEL2_HAIRSTYLE		13
#define CFGCODE_AVATARMODEL3_HAIRSTYLE		14
#define CFGCODE_AVATARMODEL4_HAIRSTYLE		15
#define CFGCODE_AVATARMODEL5_HAIRSTYLE		16

#define CFGCODE_AVATARMODEL1_UPPERSTYLE		17
#define CFGCODE_AVATARMODEL2_UPPERSTYLE		18
#define CFGCODE_AVATARMODEL3_UPPERSTYLE		19
#define CFGCODE_AVATARMODEL4_UPPERSTYLE		20
#define CFGCODE_AVATARMODEL5_UPPERSTYLE		21

#define CFGCODE_AVATARMODEL1_LOWERSTYLE		22
#define CFGCODE_AVATARMODEL2_LOWERSTYLE		23
#define CFGCODE_AVATARMODEL3_LOWERSTYLE		24
#define CFGCODE_AVATARMODEL4_LOWERSTYLE		25
#define CFGCODE_AVATARMODEL5_LOWERSTYLE		26

#define CFGCODE_EXP_POINT			27
#define CFGCODE_EFF_VALUE			28
#define CFGCODE_ESTIMATE_EFF		29
#define CFGCODE_ESTIMATE_DIFF		30
#define CFGCODE_ESTIMATE_ADD		31
#define CFGCODE_LVUP_EXP			32
#define CFGCODE_STATUP				33


#define CFGCODE_COURT				38
#define CFGCODE_DISCONNECT			39   //강제종료
#define CFGCODE_CHANGE_POS_BOUND	40   //포지션분화 기준 렙

#define CFGCODE_CHARACTERSLOT_INFO	41   //캐릭터 슬롯 번호

#define CFGCODE_PCBANG_BONUS_ADD	42   //PC방에서 보너스 추가값


#define CFGCODE_SHOOT_CHECK_COUNT	43
#define CFGCODE_EVENT_URL			44	// 클라이언트 첫 화면에 이벤트 URL 사용 여부. 1: 사용 0 : 안사용 2005. 11. 8

#define CFGCODE_EXP_POINT_BEGINNER	45	// 왕 초보 채널 경험치 및 포인트 

#define CFGCODE_EXP_POINT_5_5		46  /// 풀코트(5:5)에서의 경험치 및 포인트

#define CFGCODE_FULLCOURT_UNIFORM	47  /// 풀코트용 유니폼


#define CFGCODE_EXP_POINT_4_4		48  /// 풀코트(5:5)에서의 경험치 및 포인트


#define UNIT_STDHEIGHT_OVER		2


#define POSITION_CODE_CENTER		0
#define POSITION_CODE_FOWARD		1
#define POSITION_CODE_GUARD			2
#define POSITION_CODE_POWER_FOWARD	3
#define POSITION_CODE_SMALL_FOWARD	4
#define POSITION_CODE_POINT_GUARD	5
#define POSITION_CODE_SHOOT_GUARD	6


/////////////이 외의 기본적인 ErrorCode는 Nexus에 정의되어 있다.

// login error code
#define LOGIN_FAIL_FAILCHANNEL		-4
#define LOGIN_FAIL_ALREADYCONNECT	-5
#define LOGIN_FAIL_LOADAVATAR		-6
#define LOGIN_FAIL_ADDUSER			-7
#define LOGIN_FAIL_ANOTHER_L_SERVER	-8
#define LOGIN_FAIL_ANOTHER_G_SERVER	-9
#define LOGIN_FAIL_NO_PERMIT		-10
#define LOGIN_FAIL_VER_ERROR		-11
#define LOGIN_FAIL_ADD_NEWUSER		-12

////// WCG
#define LOGIN_FAIL_NOT_WCG_LEAGUE		-13

// PCLeague
#define LOGIN_FAIL_NOT_PCROOM_LEAGUE	-14


////////////////////// League Up ///////////////////


#define GAME_POSITION_UP		15
#define GAME_LEAGUE_UP_MAJOR	16
#define GAME_LVUP_BOUND2		31
#define GAME_LVUP_MAX			45

#define LEAGUE_UP_MSG1 "League Up To Major League"
#define LEAGUE_UP_MSG2 "League Up To AllStar League"


#define LIST_MODE_WHOLEROOM		-4
#define LIST_MODE_WHOLETEAM		-5
#define LIST_MODE_MY_CLUB		-6
#define LIST_MODE_TRAINING_WHOLEROOM	-7
#define LIST_MODE_TRAINING_WAITROOM		-8
#define LIST_MODE_WAIT_TEAM_HALF		-9		//// 통합후 하프 / 풀을 로비에서 선택하게 됨 2006 09 14 sclee
#define LIST_MODE_WAIT_TEAM_FULL		-10		//// 통합후 하프 / 풀을 로비에서 선택하게 됨 2006 09 14 sclee
/////////////////////////// Structure /////////////////////////////////////////////

//////////// Ranking  ////////////
#define MAX_COMMENT_LENGTH 30 //96으로 
#define MAX_RANK_PER_PAGE  13

#define MAX_RANK_COUNT		10000
#define MAX_RANK_LIST_NUM	1000

#define MAX_SEASON_RANK_NUM	17  //랭킹표시하는 항목수
#define MAX_TOTAL_RANK_NUM  10
#define MAX_NEW_RECORD		12

#define RANK_TYPE_NUM			3
#define RANK_TYPE_SEASON		0
#define RANK_TYPE_TOTAL			1
#define RANK_TYPE_NEW_RECORD	2

#define LEAGUE_TYPE_NUM			3
#define LEAGUE_TYPE_ROOKIE		0
#define LEAGUE_TYPE_MAJOR		1
#define LEAGUE_TYPE_ALLSTAR		2

#define RANK_POINT			0
#define RANK_POINT_AVR		1
#define RANK_3POINT			2
#define RANK_2POINT_RATE	3
#define RANK_3POINT_RATE	4
#define RANK_ASIST			5
#define RANK_ASIST_AVR		6
#define RANK_REBOUND		7
#define RANK_REBOUND_AVR	8
#define RANK_BLOCK			9
#define RANK_BLOCK_AVR		10
#define RANK_STEAL			11
#define RANK_STEAL_AVR		12
#define RANK_WINPOINT		13
#define RANK_WINPOINT1ON1	14
#define RANK_PLAY_TIME		15
#define RANK_POG_NUM		16

#define TOTAL_POINT			0
#define TOTAL_3POINT		1
#define TOTAL_ASIST			2
#define TOTAL_REBOUND		3
#define TOTAL_BLOCK			4
#define TOTAL_STEAL			5
#define TOTAL_WINPOINT		6
#define TOTAL_WINPOINT1ON1	7
#define TOTAL_PLAYTIME		8
#define TOTAL_POG_NUM		9


#define MAX_POINT_GAME		0
#define MAX_3POINT_GAME		1
#define MAX_ASIST_GAME		2
#define MAX_REBOUND_GAME	3
#define MAX_BLOCK_GAME		4
#define MAX_STEAL_GAME		5
#define MAX_POINT_SEASON	6
#define MAX_3POINT_SEASON	7
#define MAX_ASIST_SEASON	8	
#define MAX_REBOUND_SEASON	9
#define MAX_BLOCK_SEASON	10	
#define MAX_STEAL_SEASON	11


//#define MVP_TITLE_NUM		17

#define MAX_RANK_AVATAR_FEATURE_NUM	5000

#define MAX_ALIAS_LENGTH	20

typedef struct SRankInfo
{
	int  iRank;
	int  iGameIDIndex;		////  GameIDIndex추가함  2006 08 22
	char szGameID[MAX_USERID_LENGTH+1];
	int  iValue;

/*	SRankInfo()
	{
		iRank = 0;
		iGameIDIndex = 0;
		strcpy(szGameID,"");
		iValue = 0;
//		iIsComment = -1;
	}
*/
	void Init()
	{
		iRank = 0;
		iGameIDIndex = 0;
		strcpy(szGameID,"");
		iValue = 0;
	}

}SRankInfo;


typedef struct SFSSeasonRankList
{
	SRankInfo *pUserRank[MAX_SEASON_RANK_NUM];
	int		   iUserRankNum[MAX_SEASON_RANK_NUM];

	SFSSeasonRankList()
	{
		for(int i=0;i<MAX_SEASON_RANK_NUM;i++)
		{
			pUserRank[i] = NULL;
			iUserRankNum[i] = -1;
		}

	}

}SFSSeasonRankList;

typedef struct SFSTotalRankList
{
	SRankInfo *pUserRank[MAX_TOTAL_RANK_NUM];
	int		   iUserRankNum[MAX_TOTAL_RANK_NUM];


	SFSTotalRankList()
	{
		for(int i=0;i<MAX_TOTAL_RANK_NUM;i++)
		{
			pUserRank[i] = NULL;
			iUserRankNum[i] = -1;
		}

	}

}SFSTotalRankList;

typedef struct SNewRecordInfo
{
int iLeague;
int iCategory;
char szGameID[MAX_USERID_LENGTH+1];
int iValue;
char szComment[MAX_COMMENT_LENGTH+1];

}SNewRecordInfo;


typedef struct SNewRecordList
{
	SNewRecordInfo NewRecord[MAX_NEW_RECORD];

}SNewRecordList;

/*
typedef struct STitle
{
	char szTitleName[MAX_ALIAS_LENGTH+1];
	int  iCategory;
	int  iSp;
	int  iExp;

	STitle()
	{
		memset(szTitleName , 0 , sizeof(char) * (MAX_ALIAS_LENGTH +1));
		iCategory = 0;
		iSp = 0;
		iExp = 0;
	};

}Stitle;

typedef struct STitleList
{
	STitle SeasonTitleAlias[MAX_SEASON_RANK_NUM+1];  //mvp때문에 하나추가
	STitle TotalTitleAlias[MAX_TOTAL_RANK_NUM];

}STitleList;
*/
/////////////////////////////////////////



///////// Item /////////////////
/// item
#define MAX_ITEMNAME_LENGTH     40
#define MAX_ITEMCOMMENT_LENGTH  100
#define MAX_ITEMCHANNEL_NUM		12
#define MAX_USERITEM_NUM		50
#define MAX_SHOPITEMLIST_PER_PAGE   6
#define MAX_USERITEMLIST_PER_PAGE   12

#define MAX_UNIFORMLIST_PER_PAGE   6		/// 유니폼관리에서 페이지당 개수  2006 06 04  sclee

#define ITEM_NEW_DATE			14

#define ITEM_PROPERTY_NORMAL			0
#define ITEM_PROPERTY_TIME				1
#define ITEM_PROPERTY_EXHAUST			2

#define ITEM_PROPERTY_EVENT				4		//// 이벤트용 아이템


/////////////// 클라이언트와 사용되는 아이템 속성 번호 /////////
#define ITEM_PROPERTY_KIND_EXP_POINT	0
#define ITEM_PROPERTY_KIND_STAT_1		1
#define ITEM_PROPERTY_KIND_STAT_2		2

#define ITEM_PROPERTY_KIND_PCROOM_EXP_POINT		5

#define ITEM_PROPERTY_KIND_WIN_TATOO	6	//// 승리시에만 적용되는 문신 2006 06 05  sclee


//////////////  서버와 디비간에 사용되는 아이템 속성 번호 ///////////////


////////////////// 의상 ///////////////////////
///// 0 ~ 99 번 - 스탯속성
#define MIN_STAT_PROPERTY_NUM				0
#define MAX_STAT_PROPERTY_NUM				99

///// 100~ 199 번 - 경험치 및 포인트 속성 
#define MIN_BONUS_EXP_PROPERTY_NUM				100
#define MAX_BONUS_EXP_PROPERTY_NUM				199

#define PCROOM_BONUS_EXP_POINT_PROPERTY			199   //// PC방용은 따로


#define MIN_WIN_BONUS_EXP_PROPERTY_NUM_1		103		//// 승리문신 3가지 종류 
#define MIN_WIN_BONUS_EXP_PROPERTY_NUM_2		104
#define MIN_WIN_BONUS_EXP_PROPERTY_NUM_3		105

///////////////////////////////////////////////

#define CHARACTER_SLOT_PROPERTY			300
#define SKILL_SLOT_PROPERTY				301
//#define EXTRA_CHARACTER_SLOT_PROPERTY	302   /// delete  2006 06 22
#define CHARACTER_SLOT_PROPERTY_POINT	302	  /// 포인트판매 슬롯 


#define MAX_ITEM_STAT_LV				5		//// 스탯속성 아이템의 레벨조건 개수 : 현재 1 , 16 , 31 세 개


//// ItemShop 및 내 아이템 tab분류
////	0	추천
////	1 	헤어
////	2	상의
////	3	하의
////	4	세트
////	5	신발
////	6	장식
////	7	문신
////	8	기타
////	9	유니폼
////	10	PC방

#define ITEM_KIND_PCROOM		10

//// 나이키 아이템이 11

#define ITEM_KIND_FULL_COURT_UNIFORM	12

typedef struct SDateInfo
{
	int iYear;
	int iMonth;
	int iDay;
	int iHour;
	int iMin;

	SDateInfo()
	{
		iYear = 0;
		iMonth = 0;
		iDay = 0;
		iHour = 0;
		iMin = 0;

	}

} SDateInfo;


typedef struct SItemInfo
{
	int iItemCode0;
	int iKind;

	SItemInfo()
	{
		Reset();
	};

	void Reset()
	{
		iItemCode0 = 0;
		iKind = 0;

	};

}SItemInfo;

typedef struct SUserItemInfo : public SItemInfo
{
	int iItemIdx;
	//char szItemName[MAX_ITEMNAME_LENGTH+1];	//2005.7.5 Sync With TT
	int iType;
	int iChannel;
	int iCondition;
	int iSellPrice;
	int iStatus;

	int iPropertyType;
	int iPropertyTypeValue;
	int iPropertyKind;
	int iProperty0;
	int iValue0;
	int iProperty1;
	int iValue1;

	SDateInfo DateInfo;

	SUserItemInfo()
	{
		Reset();
	};

	void Reset()
	{
		iItemIdx = 0;
		//strcpy(szItemName , "");	//2005.7.5 Sync With TT
		iType = 0;
		iChannel = 0;
		iCondition = 0;
		iSellPrice = 0;
		iStatus = -1;

		iPropertyType = -1;		// 속성종류 - 영구성 , 시간제 , 소모성 
		iPropertyTypeValue = -1;
		iPropertyKind = -1;		// 아이템 기능 - 스탯업 , 경험치포인트증가 등...
		iProperty0 = -1;
		iValue0 = -1;
		iProperty1 = -1;
		iValue1 = -1;

		SItemInfo::Reset();
	};

}SUserItemInfo;


typedef struct SShopItemInfo : public SItemInfo
{
	int iItemCode1;
	int iItemCode2;
	int iItemCode3;
	int iItemCode4;
	//char szItemName[MAX_ITEMNAME_LENGTH+1];	//2005.7.5 Sync With TT
	//char szComment[MAX_ITEMCOMMENT_LENGTH+1];	//2005.7.5 Sync With TT
	int iType;	// 0: 기본제공   1: Coin  2: Point
	int iisUniform; //// 0 : 일반아이템 , 1: 유니폼 , 2: 겸용아이템 여부  
	int iRecommend;
	int iCondition;	// 0: 남자 1: 여자 2: 모두 
	int iLvCondition;
	int iChannel; 
	int iPrice;
	int iIsNew;
	int iIsHot;
	int iStatus;
	int iPropertyType;	// 속성종류 - 영구성 , 시간제 , 소모성 
	int iPropertyKind;

	int iPCRoom;

	int iTotStock;
	int iStock;

	SShopItemInfo()
	{
		Reset();
	};

	void Reset()
	{
		iItemCode1 = 0;
		iItemCode2 = 0;
		iItemCode3 = 0;
		iItemCode4 = 0;
		//strcpy(szItemName , "");	//2005.7.5 Sync With TT
		//strcpy(szComment , "");	//2005.7.5 Sync With TT
		iType = 0;
		iChannel = 0;
		iRecommend = 0;
		iCondition = 0;
		iLvCondition = 0;
		iPrice = 0;
		iIsNew = 0;
		iIsHot = 0;
		iStatus = 0;
		iPropertyType = 0;
		iPropertyKind = 0;

		iPCRoom	 = 0;		// 1 : 기본   2 :  PC전용 아이템

		iTotStock = 0;
		iStock = 0;


		SItemInfo::Reset();
	};

}SShopItemInfo;

/*

typedef struct SItemProperty
{

	int iCount;
	int iIdx;

	int iType;
	int iProperty0;
	int iValue0;
	int iProperty1;
	int iValue1;


	SItemProperty()
	{
		Reset();
	}

	void Reset()
	{
		iCount = 0;
		iIdx = -1;

		iType = -1;
		iProperty0 = -1;
		iValue0 = -1;
		iProperty1 = -1;
		iValue1 = -1;

	};

}SItemProperty;

*/


typedef struct SItemProperty
{
	int iCount;
	int iIdx;

	int iPropertyKind;
//	int iLv;			/// 아이템속성에 레벨 추가  2006 06 04 sclee
	int iSelectNum;
	int iCategory;

	int iProperty;
	int iValue;
	int iPriceType;
	int iPrice;


	SItemProperty()
	{
		Reset();
	}

	void Reset()
	{
		iCount = 0;
		iIdx = -1;

		iPropertyKind = 0;
//		iLv = 0;
		iSelectNum = 0;
		iCategory = 0;

		iProperty = 0;
		iValue = 0;
		iPriceType = 0;
		iPrice = 0;
	};

}SItemProperty;



#define ITEM_CONFIG_ITEM_TERM		0		//아이템의 선택가능 한 기간 
#define ITEM_CONFIG_ITEM_COUNT		1		//아이템의 선택가능 한 수량


 
typedef struct SItemPrice
{
	int iCount;
	int iIdx;

	int iSellType;
	int iPropertyValue;
	int iPrice;

	int iContentsCode;

	int iPrice2;
	int iContentsCode2;

	SItemPrice()
	{
		iCount = 0;
		iIdx = -1;

		iSellType = -1;
		iPropertyValue = -1;
		iPrice = 0;
		
		iContentsCode = -1;

		iPrice2 = 0;
		iContentsCode2 = -1;
	}

}SItemPrice;



//// PC방 전용 지급 아이템
typedef struct SPCRoomItem
{
	int iItemCode;
	int iChannel;
	short sSex;
	short sStat;
	short sUnderValue;
	short sOverValue;

}SPCRoomItem;



//// 토너먼트용 지급 아이템		2006 07 20  sclee
typedef struct STnmtItem
{
	int   iItemCode;
	short sPropertyKind;
	short sStat0;
	short sValue0;
	short sStat1;
	short sValue1;

	short sTerm;
	int	  iPrice;
	
}STnmtItem;



////////// Skill //////////

#define MAX_SKILL_LIST_PAGE		5

#define MAX_SKILL_NAME_LEN		40
#define MAX_SKILL_COMMENT_LEN	100

#define MAX_SKILL_PARAM_NUM		7

#define SKILL_TYPE_ALL			-1
#define SKILL_TYPE_SKILL		2
#define SKILL_TYPE_FREESTYLE	3


#define SKILL_POS_CENTER		0
#define SKILL_POS_POWER_FOWARD	1
#define SKILL_POS_SMALL_FOWARD	2
#define SKILL_POS_POINT_GUARD	3
#define SKILL_POS_SHOOT_GUARD	4


typedef struct SSkillShopInfo
{
	int iSkillNo;
	int iKind;
	int iCategory;
	int iType;
	//char szName[MAX_SKILL_NAME_LEN+1];	//2005.7.5 Sync With TT
	//char szComment[MAX_SKILL_COMMENT_LEN+1];	//2005.7.5 Sync With TT
	int iCondition0;
	int iCondition1;
	int iaLvCondition[MAX_SKILL_PARAM_NUM];
	int iaSkillPoint[MAX_SKILL_PARAM_NUM];
	int iaCoin[MAX_SKILL_PARAM_NUM];

	int iaContentsCode[MAX_SKILL_PARAM_NUM];		

	SSkillShopInfo()
	{
		iSkillNo = 0;
		iKind = 0;
		iCategory = 0;
		iType = 0;
		//strcpy(szName , "");	//2005.7.5 Sync With TT
		//strcpy(szComment , "");	//2005.7.5 Sync With TT
		iCondition0 = 0;
		iCondition1 = 0;
		memset( iaLvCondition , 0 , sizeof(int) * MAX_SKILL_PARAM_NUM ) ;
		memset( iaSkillPoint , 0 , sizeof(int) * MAX_SKILL_PARAM_NUM ) ;
		memset( iaCoin , 0 , sizeof(int) * MAX_SKILL_PARAM_NUM ) ;
		memset( iaContentsCode , 0 , sizeof(int) * MAX_SKILL_PARAM_NUM ) ;

	}

}SSkillShopInfo;

typedef struct SSkillInfo
{
	int iUserPosition;  //현재의 유저포지션
	int iSkillNo;
	int iKind;
	int iCategory;
	int iType;
	//char szName[MAX_SKILL_NAME_LEN+1];	//2005.7.5 Sync With TT
	//char szComment[MAX_SKILL_COMMENT_LEN+1];	//2005.7.5 Sync With TT
	int iPosition[2];	//사용가능 한 포지션 
	int iLv[2];
	int iSkillPoint[2];
	int iCoin[2];
	int iContentsCode[2];
	int iCondition0;
	int iCondition1;
	int iStatus;


	SSkillInfo()
	{
		iUserPosition = 0;
		iSkillNo = 0;
		iKind = 0;
		iCategory = 0;
		iType = 0;
		//strcpy(szName , "");	//2005.7.5 Sync With TT
		//strcpy(szComment , "");	//2005.7.5 Sync With TT
		memset(iPosition , -1 , sizeof(int) * 2 );
		memset(iLv , -1 , sizeof(int) * 2 );
		memset(iSkillPoint , -1 , sizeof(int) * 2 );
		memset(iCoin , -1 , sizeof(int) * 2 );
		memset(iContentsCode , -1 , sizeof(int) * 2 );
		iCondition0 = 0;
		iCondition1 = 0;
		iStatus = 0;

	}

}SSkillInfo;

#define GET_FS_CONDITION0(Param0 , Param1)  ( Param0 + Param1 - 100 )

///// Training //////

#define MAX_TRAINING_NAME_LEN	40
#define MAX_TRAINING_COMMENT_LEN	100
#define MAX_TRAINING_PARAM_NUM	2 

#define SKILL_POSITION_ALL		0
#define SKILL_POSITION_CENTER	1
#define SKILL_POSITION_FOWARD	2
#define SKILL_POSITION_GUARD	3

typedef struct STrainingInfo
{
	int iTrainingNo;
	int iCategory;
	int iType;
	int iTrainingLv;
	//char szName[MAX_TRAINING_NAME_LEN+1];	//2005.7.5 Sync With TT
	//char szComment[MAX_TRAINING_COMMENT_LEN+1];	//2005.7.5 Sync With TT
	int iGamePosition;
	int iConditionLv;
	int iPrice;
	int iaStat[MAX_TRAINING_PARAM_NUM];
	int iaValue[MAX_TRAINING_PARAM_NUM];

	STrainingInfo()
	{
		iTrainingNo = 0;
		iCategory = 0;
		iType = 0;
		iTrainingLv = 0;
		//strcpy(szName, "");	//2005.7.5 Sync With TT
		//strcpy(szComment , "");	//2005.7.5 Sync With TT
		iGamePosition = 0;
		iConditionLv = 0;
		iPrice = 0;
		memset( iaStat , 0 , sizeof(int) * MAX_TRAINING_PARAM_NUM );
		memset( iaValue , 0 , sizeof(int) * MAX_TRAINING_PARAM_NUM ) ;

	}

}STrainingInfo;



//// history  /////////

#define MAX_HISTORY_LEGNTH		128
#define MAX_HISTORY_LIST		10


typedef struct SHistoryInfo
{
	int iLeague;
	int iSeason;		
	int iCategory;	
	int iRank;
}SHistoryInfo;

typedef struct SAvatarHistory
{
	SHistoryInfo * paHistory;	//과거의 히스토리
	int		iHistoryNum;
	SAvatarHistory()
	{
		paHistory = NULL;	
	}

}SAvatarHistory;

///// Avatar //////////////

typedef struct SAvatarRank
{
	int iSeasonRank[MAX_SEASON_RANK_NUM];
	int iTotalRank[MAX_TOTAL_RANK_NUM];

	SAvatarRank()
	{
		for(int i=0;i<MAX_SEASON_RANK_NUM;i++)
			iSeasonRank[i] = -1;
		for(i=0;i<MAX_TOTAL_RANK_NUM;i++)
			iTotalRank[i] = -1;

	}

}SAvatarRank;

#define MAX_STAT_NUM	14	//// 12에서 14로 바뀜 2006 04 17 sclee

typedef struct SAvatarStatus
{
	int  iGamePosition;
	int  iHeight;
	int  iWeight;
	int  iStatRun;			// 달리기 
	int  iStatJump;			// 점프 
	int  iStatStr;			// 몸싸움 
	int  iStatPass;			// 패스 
	int  iStatDribble;		// 드리블 
	int  iStatRebound;		// 리바운드 
	int  iStatBlock;			// 블록 
	int  iStatSteal;		// 스틸 
	int  iStat2Point;			// 2점슛 
	int  iStat3Point;			// 3점슛 
	int  iStatDrive;			// 드라이브인 
	int  iStatClose;	

	int  iStatRunBase;
	int  iStatJumpBase;
	int  iStatStrBase;
	int  iStatPassBase;
	int  iStatDribbleBase;
	int  iStatReboundBase;
	int  iStatBlockBase;
	int  iStatStealBase;
	int  iStat2PointBase;
	int  iStat3PointBase;
	int  iStatDriveBase;
	int  iStatCloseBase;	


	/////////추가된 능력치 2006 04 17  
	short sStatStam;		/// 스태미너
	short sStatRec;			/// 회복력 

	short sStatStamBase;
	short sStatRecBase;


	SAvatarStatus()
	{
		Reset();
	};

	void Reset()
	{
		iGamePosition = 0;
		iHeight = 0;
		iWeight = 0;
		iStatRun = 0;
		iStatJump = 0;
		iStatStr = 0;
		iStatPass = 0;
		iStatDribble = 0;
		iStatRebound = 0;
		iStatBlock = 0;
		iStatSteal = 0;
		iStat2Point = 0;
		iStat3Point = 0;
		iStatDrive = 0;
		iStatClose = 0;

		iStatRunBase = 0;
		iStatJumpBase = 0;
		iStatStrBase = 0;
		iStatPassBase = 0;
		iStatDribbleBase = 0;
		iStatReboundBase = 0;
		iStatBlockBase = 0;
		iStatStealBase = 0;
		iStat2PointBase = 0;
		iStat3PointBase = 0;
		iStatDriveBase = 0;
		iStatCloseBase = 0;


	};
}SAvatarStatus;


////// User Skill  ////////////

#define MAX_SKILL_SLOT			16
#define MAX_SKILL_STOCK_LEGNTH	200

#define MAX_USER_SKILL_PER_PAGE	10


////  확장 스킬 슬롯 정보 /////////////
typedef struct SExtraSkillSlot
{
	bool	bUse;			// 사용여부

	int		iItemCode;			// 슬롯 아이템 번호
	short	sSlotCount;		// 슬롯 개수 
	int		iUseTerm;

	
	SDateInfo	EndDate;	//슬롯 사용 종료날짜

	SExtraSkillSlot()
	{
		Reset();

	}

	void Reset()
	{
		bUse = false;
		iItemCode = 0;
		sSlotCount = 0;	
		iUseTerm = 0;

	}

}SExtraSkillSlot;


typedef struct SAvatarSkill
{
	int  iSkill0;
	int  iSkill1;

	int  iBasicSkill;
	int  iaUseSkill[MAX_SKILL_SLOT];
	int  iaUseSkillType[MAX_SKILL_SLOT];

	char szUseSkill[MAX_SKILL_STOCK_LEGNTH+1];

	int  iSkillStock0;
	int  iSkillStock1;
	
	int  iUseSkillSlotNum;	
	int  iMaxSkillSlotNum;

	
	int  iFreestyle0;
	int  iFreestyle1;
	
	int  iBasicFreestyle;
	int  iaUseFreestyle[MAX_SKILL_SLOT];
	int  iaUseFreestyleType[MAX_SKILL_SLOT];

	char szUseFreestyle[MAX_SKILL_STOCK_LEGNTH+1];

	int  iFreestyleStock0;
	int  iFreestyleStock1;
	
	int  iUseFreestyleSlotNum;	
	int  iMaxFreestyleSlotNum;


	SExtraSkillSlot		SkillSlot[2];	
	int					iPCBangBonusSlot;

	int  iaTraining[MAX_STAT_NUM];

	SAvatarSkill()
	{
		iSkill0 = 0;
		iSkill1 = 0;

		iBasicSkill = 0;
		
		memset( iaUseSkill , -1 , sizeof(int) * MAX_SKILL_SLOT );
		memset( iaUseSkillType , -1 , sizeof(int) * MAX_SKILL_SLOT );
		memset( szUseSkill , 0 , sizeof(char) * (MAX_SKILL_STOCK_LEGNTH+1) );

		iSkillStock0 = 0;
		iSkillStock1 = 0;

		iUseSkillSlotNum = 0;	
		iMaxSkillSlotNum = 0;		

		iFreestyle0 = 0;
		iFreestyle1 = 0;
	
		iBasicFreestyle = 0;

		memset( iaUseFreestyle , -1 , sizeof(int) * MAX_SKILL_SLOT );
		memset( iaUseFreestyleType , -1 , sizeof(int) * MAX_SKILL_SLOT );
		memset( szUseFreestyle , 0 , sizeof(char) * (MAX_SKILL_STOCK_LEGNTH+1) );

		iFreestyleStock0 = 0;
		iFreestyleStock1 = 0;
	
		iUseFreestyleSlotNum = 0;	
		iMaxFreestyleSlotNum = 0;

		iPCBangBonusSlot = 0;

		memset( iaTraining , 0 , sizeof(int) * MAX_STAT_NUM );
	}


}SAvatarSkill;



/////// Record ////////////////
typedef struct SAvatarSeasonRecord
{
	int iWin;
	int iLose;
	int iPoint2Trial;
	int iPoint3Trial;
	int iGameNumber;


	int iaSeasonRecord[MAX_SEASON_RANK_NUM];

	SAvatarSeasonRecord()
	{
		iWin = 0;
		iLose = 0;

		iPoint2Trial = 0;
		iPoint3Trial = 0;
		iGameNumber = 0;

		memset( iaSeasonRecord , 0 , sizeof(int) * MAX_SEASON_RANK_NUM );
	}


}SAvatarSeasonRecord;


typedef struct SAvatarTotalRecord
{
	int  iTotalWin;
	int  iTotalLose;
	int  iDisconnectPoint;  ///// 1018일
		
	int iaTotalRecord[MAX_TOTAL_RANK_NUM];

	SAvatarTotalRecord()
	{
		iTotalWin = 0;
		iTotalLose = 0;
		iDisconnectPoint = 0;  ///// 1018일 

		memset( iaTotalRecord , 0 , sizeof(int) * MAX_TOTAL_RANK_NUM );
	}

}SAvatarTotalRecord;



///// 옷가방 정보 추가 ///
/*
typedef struct SAvatarFeatureBag
{
	bool	bUse;
	int		iChannel;
	int		iSlot[MAX_ITEMCHANNEL_NUM];

	SAvatarFeatureBag()
	{
		bUse = false;
		iChannel = 0;
		memset( &iSlot , -1, sizeof(int) * MAX_ITEMCHANNEL_NUM );
	};

}SAvatarFeatureBag;

*/

typedef struct SAvatarInfo
{

	//// 풀코트전용 캐릭터가 들어가면서 기존의 사용안하던 extra슬롯을 하프/풀코트구분용으로 사용한다  2006 03 12  sclee
//	int  iType; // 0 : Basic Empty    1: Extra Empty   2:  Basic Use   3:  Extra Use
	int  iType; // 0 : Half Empty    1: Full Empty   2:  Half Use   3:  Full Use

	char szUserID[MAX_USERID_LENGTH + 1];  //// 삭제하자 
	char szGameID[MAX_USERID_LENGTH + 1];
	
	int  iGameIDIndex;		//////////// 캐릭터 SeiralNum에 해당하는 변수 추가함, szGameID 를 안쓰고 iGameIDIndex를 사용하자  2006 08 09 

	int  iSex;
	int  iCharacterType;
	int  iFace;
	int	 iLv;
	int	 iExp;

	int  iDebutYear;
	int  iDebutMonth;
	int  iDebutMajorYear;
	int  iDebutMajorMonth;
	int  iDebutAllstarYear;
	int  iDebutAllstarMonth;

	int  iDisconnected;

	int  iLeague;

	int  iClubCode;
	int  iIsClubMember;
	short iGameOpt;
	
	SAvatarStatus  Status;
//	SAvatarHistory History;
	SAvatarRank	   AvatarRank;
	SAvatarSeasonRecord	SeasonRecord;
	SAvatarTotalRecord  TotalRecord;

	SAvatarSeasonRecord	SeasonRecordFullCrt;		//// 풀코트용 기록  2006 04 18 sclee
	SAvatarTotalRecord  TotalRecordFullCrt;			//// 풀코트용 기록  2006 04 18 sclee
	SAvatarRank			AvatarRankFullCrt;					//// 풀코트용 랭킹  2006 04 18 sclee
	
	SAvatarSkill	Skill;

	int  iUsedFeatureChnNum;
	int  iChannel;
	int  FeatureInfo[MAX_ITEMCHANNEL_NUM];

//	SAvatarFeatureBag	FeatureBag[2];  // 옷가방은 두개까지

	SAvatarInfo()
	{
		Reset();
	};

	void Reset()
	{
		//iType = 0;
		strcpy(szUserID, "");
		strcpy(szGameID, "");

		iGameIDIndex = -1;

		iSex = 0;
		iCharacterType = 1;
		iFace  = 1;
		iLv = 0;
		iExp = 0;
		iGameOpt = 0;

		iDebutYear = 0;
		iDebutMonth = 0;
		iDebutMajorYear = 0;
		iDebutMajorMonth = 0;
		iDebutAllstarYear = 0;
		iDebutAllstarMonth = 0;
		iDisconnected = 0;

		iLeague = 0;
		iClubCode = 0;
		iIsClubMember = 0;
		iChannel = 0;
		memset( &FeatureInfo, -1, sizeof(int) * MAX_ITEMCHANNEL_NUM );
	};
}SAvatarInfo;

/////   Config   ///////////

typedef struct SFSConfigInfo
{
	int iCode;
	int iIdxNo;
	int iParam[MAX_DBCONFIG_PARAM_NUM];
} SFSConfigInfo;


typedef struct SFSProcessInfo
{
	int iGameType;						// 게임종류		
	int iProcessID;						
	int iServiceID;						
	int iChannelType;					// 채널이 Single Lobby or Multi Lobby 이냐를 가리킨다.
	char szIP[MAX_IPADDRESS_LENGTH +1];
	int iPort;
	char szGameName[MAX_GAME_NAME + 1];
	UINT uUserCount;
	UINT uMaxUser;
	UINT uMaxChannelNum;				// 이 프로세스 안의 최대 채널 수
	UINT uMinLv;
	UINT uMaxLv;
	int	 iGameMode;						/// 0 : 하프코트  1: 풀코트   2006 03 15 sclee
	int  iServerMode;					/// 0: 일반서버 1:통합서버  2006 06 02 sclee
	int  iTournamentMode;				//	0:일반 1~:토너먼트 Config Index	Added by NIY - 2006.07.03 
}SFSProcessInfo;


typedef struct SLocationInfo	/// 수정함 2006 08 09
{
	char szUserID[MAX_USERID_LENGTH + 1];
	char szGameID[MAX_USERID_LENGTH + 1];
	int  iUserIDIndex;
	int  iGameIDIndex;
	int	 iLocation;
	char szIPAddr[MAX_IPADDRESS_LENGTH +1];
	int  iPort;
}SLocationInfo;



///// Record /////////////////
 
#define GAME_RECORD_NUM				17
#define GAME_RECORD_POINT2			0
#define GAME_RECORD_POINT2TRIAL		1
#define GAME_RECORD_POINT3			2
#define GAME_RECORD_POINT3TRIAL		3
#define GAME_RECORD_REBOUND			4
#define GAME_RECORD_STEAL			5
#define GAME_RECORD_ASIST			6
#define GAME_RECORD_BLOCK			7
#define GAME_RECORD_WINPOINT		8
#define GAME_RECORD_WINPOINT1ON1	9
#define GAME_RECORD_PLAYTIME		10
#define GAME_RECORD_POG				11
#define GAME_RECORD_EFF				12
#define GAME_RECORD_EXP				13
#define GAME_RECORD_WIN				14
#define GAME_RECORD_LVUP			15
#define GAME_RECORD_SKILLPOINT		16


typedef struct SFSGameRecord
{
	int iaGameRecord[GAME_RECORD_NUM];

	SFSGameRecord()
	{
		Reset();
	}
	~SFSGameRecord()
	{
	}

	void Reset()
	{
		for(int i =0 ;i < GAME_RECORD_NUM ;i++)
		{
			iaGameRecord[i] = 0;
		}
	}

}SFSGameRecord;


typedef struct SGetGameExpPoint {
	int iEvtBonusExp;
	int iWinContinueExp;
	int iTeamPowerExp;
	int iItemBonusExp;
	int iPCStationBonusExp;

	int iEvtBonusPoint;
	int iWinContinuePoint;
	int iTeamPowerPoint;
	int iItemBonusPoint;
	int iPCStationBonusPoint;

	SGetGameExpPoint()
	{
		Reset();
	}

	void Reset()
	{
		iEvtBonusExp = 0;
		iWinContinueExp = 0;
		iTeamPowerExp = 0;
		iItemBonusExp = 0;
		iPCStationBonusExp = 0;

		iEvtBonusPoint = 0;
		iWinContinuePoint = 0;
		iTeamPowerPoint = 0;
		iItemBonusPoint = 0;
		iPCStationBonusPoint = 0;
	}

}SGetGameExpPoint;


//////////////////  게임접속후 기록 및 경험치등에 관한 로그남길때 사용하는 자료

typedef struct SGameRecordLog
{
	bool	bUse;

	char szLoginTime[20+1];
	char szLogoutTime[20+1];
	short sLoginLv;
	int iLoginExp;
	int iLoginSkillPoint;
	int iLoginWin;
	int iLoginLose;
	int iLoginPoint;
	int iLoginPoint3;
	int iLoginAsist;
	int iLoginRebound;
	int iLoginBlock;
	int iLoginSteal;
	int iLoginWinPoint;
	int iLoginWinPoint1on1;
	int iLoginPlaytime;
 
	SGameRecordLog()
	{
		bUse = false;

		memset( szLoginTime , 0 , 20+1 );
		memset( szLogoutTime , 0 , 20+1 );
		sLoginLv = 0;
		iLoginExp = 0;
		iLoginSkillPoint = 0;
		iLoginWin = 0;
		iLoginLose = 0;
		iLoginPoint = 0;
		iLoginPoint3 = 0;
		iLoginAsist = 0;
		iLoginRebound = 0;
		iLoginBlock = 0;
		iLoginSteal = 0;
		iLoginWinPoint = 0;
		iLoginWinPoint1on1 = 0;
		iLoginPlaytime = 0;

	}

}SGameRecordLog;


#define MAX_SSN1_LENGTH		6
#define MAX_SSN2_LENGTH		7


//// 로그인시 필요한 정보
typedef struct SFSLoginInfo
{
	char szUserID[MAX_USERID_LENGTH + 1];
	char szUKey[MAX_USERKEY_LENGTH + 1];
	char szSSN1[MAX_SSN1_LENGTH+1];
	char szSSN2[MAX_SSN2_LENGTH+1];
	char szBillingID[130+1];
	int  iUserIDIndex;
//	int	 iSerialNum;
	int  iCoin;
	int  iSkillPoint;
	int  iMaxBasicSlotNum;		
	int  iMaxExtraSlotNum;		/// 확장캐릭터슬롯이 없어지고 풀코트용캐릭용 슬롯으로 사용하게 됨 2006 03 15
	///현재 시즌 정보
	int  iSeason;

	SFSLoginInfo()
	{
		memset( szUserID, 0 , sizeof(char) * (MAX_USERID_LENGTH + 1) );
		memset( szUKey, 0 , sizeof(char) * (MAX_USERKEY_LENGTH + 1) );
		memset( szSSN1, 0 , sizeof(char) * (MAX_SSN1_LENGTH + 1) );
		memset( szSSN2, 0 , sizeof(char) * (MAX_SSN2_LENGTH + 1) );
		memset( szBillingID, 0 , sizeof(char) * (130 + 1) );
		iUserIDIndex = 0;
//		iSerialNum = 0;
		iCoin = 0;
		iSkillPoint = 0;
		iMaxBasicSlotNum = 0;
		iMaxExtraSlotNum = 0;

	}

}SFSLoginInfo;



///////////////// Packet ////////////////////////////
#define S2C_FS_GAMESVR_LIST_RES		6007
#define C2S_FS_GAMESVR_LIST_REQ		6008

#define S2C_FS_GAMESVR_SELECT_RES	6009
#define C2S_FS_GAMESVR_SELECT_REQ	6010


#define C2S_CHECK_ALIVE_REQ			6083
#define S2C_CHECK_ALIVE_RES			6084



// service control
#define SERVICE_USER_DEFINED_CONTROL_BASE	128
#define SERVICE_USER_CONTROL1		SERVICE_USER_DEFINED_CONTROL_BASE+1	
#define SERVICE_USER_CONTROL2		SERVICE_USER_DEFINED_CONTROL_BASE+2	
#define SERVICE_USER_CONTROL3		SERVICE_USER_DEFINED_CONTROL_BASE+3	
#define SERVICE_USER_CONTROL4		SERVICE_USER_DEFINED_CONTROL_BASE+4	
#define SERVICE_USER_CONTROL5		SERVICE_USER_DEFINED_CONTROL_BASE+5
#define SERVICE_USER_CONTROL6		SERVICE_USER_DEFINED_CONTROL_BASE+6	


#endif



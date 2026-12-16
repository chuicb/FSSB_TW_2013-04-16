// CUDPClient.cpp: implementation of the CUDPClient class.
//
//////////////////////////////////////////////////////////////////////

#include "stdafx.h"
#include "CUDPClient.h"

//////////////////////////////////////////////////////////////////////
// Construction/Destruction
//////////////////////////////////////////////////////////////////////

CUDPClient::CUDPClient() : m_DPMPacketComposer(0)
{
	m_pSocket = NULL;

	m_pReceiver = NULL;
	m_pReliableSender = NULL;

	m_pPeerMap = NULL;

	m_pTimeStamp = NULL;

	m_usBindPort = 0;
	m_usPeerID = PEERID_INVALID;

	memset(m_szServerIP, 0, sizeof(m_szServerIP));
	m_usServerPort = 0;

	m_dwDelaySimulateTime = 0;
	m_pSysBuffer = NULL;
}

CUDPClient::~CUDPClient()
{
	Release();
}

void CUDPClient::Release()
{
	if(m_pReceiver)
	{
		delete m_pReceiver;
		m_pReceiver = NULL;
	}

	if(m_pReliableSender)
	{
		delete m_pReliableSender;
		m_pReliableSender = NULL;
	}

	if(m_pPeerMap)
	{
		delete m_pPeerMap;
		m_pPeerMap = NULL;
	}

	if(m_pSocket)
	{
		delete m_pSocket;
		m_pSocket = NULL;
	}

	if(m_pSysBuffer)
	{
		delete m_pSysBuffer;
		m_pSysBuffer = NULL;
	}

	if(m_pTimeStamp)
	{
		delete m_pTimeStamp;
		m_pTimeStamp = NULL;
	}

	m_usBindPort = 0;
}


BOOL CUDPClient::Initialize( unsigned short usBindPort )
{
	Release();

	m_usBindPort = usBindPort;

	m_pPeerMap = new CPeerMap();
	m_pSocket = new CWSASocket();
	m_pReceiver = new CReceiver();
	m_pReliableSender	= new CReliableSender();
	m_pSysBuffer = new CListBuffer();
	m_pTimeStamp = new CLurkerTimer();
	m_pTimeStamp->Initialize();

	BOOL bResult = TRUE;

	if(	FALSE == m_pSocket->Create(AF_INET, SOCK_DGRAM, IPPROTO_IP, NULL, 0, WSA_FLAG_OVERLAPPED ) )											bResult = FALSE;
	if(	TRUE == bResult && FALSE == m_pSocket->Bind(usBindPort) )																				bResult = FALSE;
	if(	TRUE == bResult && FALSE == m_pReliableSender->Init(m_pSocket, m_pPeerMap, m_pTimeStamp, m_pSysBuffer ) )								bResult = FALSE;
	if(	TRUE == bResult && FALSE == m_pReceiver->Init(m_pSocket, m_pPeerMap, (CSender *)m_pReliableSender, m_pReliableSender, m_pTimeStamp, NULL, this ) )	bResult = FALSE;

	// DPM Packet ID 를 초기화한다.
	m_uDPMPacketID = 0;

	// 최초의 DPM Packet 을 위해서 0번 패킷은 그냥 만들어둔다. (이 패킷은 처리되지 앟는다.)
	m_DPMPacketComposer.Initialize(0);
	m_DPMPacketComposer.SetPacketType(PACKET_TYPE_DPM);
	m_DPMPacketComposer.SetPacketID(m_uDPMPacketID);
	m_DPMPacketComposer.Finalize();

	if( TRUE == bResult)	return TRUE;

	Release();
	return FALSE;
}

unsigned short CUDPClient::GenDPMPacketID()
{
	m_uDPMPacketID++;
	if(m_uDPMPacketID > 65534)		m_uDPMPacketID = 1;

	return m_uDPMPacketID;
}



BOOL CUDPClient::SendTo( CPacketComposer & PacketComposer, LPCTSTR szIPAddr, unsigned short usPort, BOOL bIsReliable )
{
	sockaddr_in toAddr;

	memset(&toAddr, 0, sizeof(toAddr));

	toAddr.sin_family = AF_INET;
	toAddr.sin_port = ::htons(usPort);
	toAddr.sin_addr.s_addr = ::inet_addr(szIPAddr);

	if(bIsReliable)
	{
		m_pReliableSender->InSendQueue(PacketComposer, toAddr);
	}
	else
	{
		m_pReliableSender->SendTo(PacketComposer, toAddr);
	}

	return TRUE;
}

int CUDPClient::Send( CPacketComposer & PacketComposer, BOOL bIsReliable)
{
	_PEER_INFO * pPeerInfo = NULL;
	pPeerInfo = (_PEER_INFO *) m_pPeerMap->FindObj(PEERID_SERVER);

	PacketComposer.SetFromPeerID(m_usPeerID);
	PacketComposer.SetToPeerID(PEERID_SERVER);

	if(pPeerInfo)
	{
		if(bIsReliable)
		{
			if( 0 == m_pReliableSender->InSendQueue(PacketComposer, pPeerInfo->PeerAddress) )
			{
				return 0;
			}
		}
		else
		{
			if( 0 == m_pReliableSender->SendTo(PacketComposer, pPeerInfo->PeerAddress) )
			{
				return 0;
			}
		}
		return -1;
	}

	return -2;
}

int CUDPClient::Send_DPM(CPacketComposer &PacketComposer)
{
	// Send_DPM() 은 클라이언트에서 호스트로만 보내는 메소드이다.
	_PEER_INFO * pPeerInfo = NULL;
	pPeerInfo = (_PEER_INFO *) m_pPeerMap->FindObj(PEERID_SERVER);

	PacketComposer.SetFromPeerID(m_usPeerID);
	PacketComposer.SetToPeerID(PEERID_SERVER);

	if(pPeerInfo)
	{
		DWORD dwSendTime = 0;	
		unsigned short usPacketID = GenDPMPacketID();

		PacketComposer.SetPacketID(usPacketID);
		
		if(0 == m_pReliableSender->SendDPMTo(m_DPMPacketComposer, PacketComposer, pPeerInfo->PeerAddress))
		{
			m_DPMPacketComposer = PacketComposer;
			return 0;
		}

		return -1;
	}

	return -2;	

}

BOOL CUDPClient::Connect( LPCTSTR szIPAddr, unsigned short usPort )
{
	CPacketComposer PacketComposer(999);
	PacketComposer.SetPacketType(PACKET_TYPE_CONN);

	strcpy(m_szServerIP, szIPAddr);
	m_usServerPort = usPort;

	SendTo( PacketComposer, szIPAddr, usPort, FALSE );

	return TRUE;
}


BOOL CUDPClient::GetPacket( CPacketDecomposer & PacketDecomposer )
{
	if(NULL == m_pReceiver)	return FALSE;
	return m_pReceiver->GetPacket(PacketDecomposer, m_dwDelaySimulateTime );
}

BOOL CUDPClient::InsertPeer( unsigned short usPeerID, sockaddr_in peerAddr )
{
	if( NULL == m_pPeerMap )				return FALSE;

	_PEER_INFO * pPeerInfo = new _PEER_INFO();
	if( NULL == pPeerInfo )	return FALSE;

	memset(pPeerInfo, 0, sizeof(_PEER_INFO));
	pPeerInfo->usPeerID = usPeerID;
	pPeerInfo->SetPeerAddress(peerAddr);

	if( TRUE == m_pPeerMap->AddObj(usPeerID, pPeerInfo) )
	{
		return TRUE;
	}
	
	delete pPeerInfo;
	pPeerInfo = NULL;
	return FALSE;
}

BOOL CUDPClient::DeletePeer( unsigned short usPeerID )
{
	if( NULL == m_pPeerMap )	return FALSE;
	return m_pPeerMap->RemoveObj(usPeerID);
}

BOOL CUDPClient::GetPeerAddr(  unsigned short usPeerID, sockaddr_in & outPeerAddr )
{
	_PEER_INFO * pPeerInfo = NULL;
	pPeerInfo = (_PEER_INFO *) m_pPeerMap->FindObj(usPeerID);

	if(pPeerInfo)
	{
		memcpy(&outPeerAddr, &pPeerInfo->PeerAddress, sizeof(outPeerAddr));
		return TRUE;
	}

	return FALSE;
}

BOOL CUDPClient::SetPeerID(unsigned short usPeerID)
{
	if( usPeerID < PEERID_CLIENT )	return FALSE;

	m_usPeerID = usPeerID;
	m_pReceiver->SetPeerID(usPeerID);
	

	sockaddr_in svrAddr;
	memset(&svrAddr, 0, sizeof(svrAddr));

	svrAddr.sin_family = AF_INET;
	svrAddr.sin_port = ::htons(m_usServerPort);
	svrAddr.sin_addr.s_addr = ::inet_addr(m_szServerIP);

	DeletePeer( PEERID_SERVER );
	InsertPeer( PEERID_SERVER, svrAddr );

	return TRUE;
}

void CUDPClient::SetDelaySimulateTime(DWORD dwDelaySimulateTime)
{
	m_dwDelaySimulateTime = dwDelaySimulateTime;
}

DWORD CUDPClient::GetDelaySimulateTime()
{
	return m_dwDelaySimulateTime;
}

BOOL CUDPClient::GetSysPacket(CPacketDecomposer & PacketDecomposer )
{
	if(NULL == m_pSysBuffer)	return FALSE;

	CListElement outListElement;
	if( TRUE == m_pSysBuffer->GetAndRmoveListHead(outListElement))
	{
		if( TRUE == PacketDecomposer.Initialize(outListElement.GetWSABuff()))
		{
			return TRUE;
		}
	}

	return FALSE;
}

DWORD CUDPClient::GetRoundTripTime()
{
	return m_pReliableSender->GetBaseRTO();
}

BOOL CUDPClient::GetLocalAddr( sockaddr_in & outLocalAddr )
{
	int iSockAddrSize = sizeof(outLocalAddr);

	if( 0 == getsockname(m_pSocket->GetHandle(),(sockaddr *) &outLocalAddr, &iSockAddrSize))
	{
		return TRUE;
	}
	else
	{
		switch(WSAGetLastError())
		{
		case WSANOTINITIALISED: //A successful WSAStartup call must occur before using this API. 
			{
				break;
			}
		case WSAENETDOWN:		//The network subsystem has failed. 
			{
				break;
			}
		case WSAEFAULT:			//The name or the namelen parameter is not a valid part of the user address space, or the namelen parameter is too small. 
			{
				break;
			}
		case WSAEINPROGRESS:	//A blocking Windows Sockets 1.1 call is in progress, or the service provider is still processing a callback function. 
			{
				break;
			}
		case WSAENOTSOCK:		//The descriptor is not a socket. 
			{
				break;
			}
		case WSAEINVAL:
			{
				break;
			}
		}
	}


	return FALSE;
}
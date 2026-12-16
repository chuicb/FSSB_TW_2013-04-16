// CUDPClient.h: interface for the CUDPClient class.
//
//////////////////////////////////////////////////////////////////////

#if !defined(AFX_CUDPCLIENT_H__0A23071D_C9F8_4313_84AE_B2315CADBD3C__INCLUDED_)
#define AFX_CUDPCLIENT_H__0A23071D_C9F8_4313_84AE_B2315CADBD3C__INCLUDED_

#if _MSC_VER > 1000
#pragma once
#endif // _MSC_VER > 1000


#include "CReceiver.h"
#include "CReliableSender.h"
#include "Packet.h"
#include "CLurkerTimer.h"
#include <list>

class CUDPClient  
{
private:
	CPacketComposer m_DPMPacketComposer;			// Double Packet Method 를 위한 Packet Composer
	unsigned short	m_uDPMPacketID;					// Double Packet Method 송신에 사용되는 Packet ID

	unsigned short	GenDPMPacketID();

public:
	BOOL Initialize( unsigned short usBindPort );

	BOOL Connect( LPCTSTR szIPAddr, unsigned short usPort );
	int	 Send( CPacketComposer & PacketComposer, BOOL bIsReliable);

	int  Send_DPM(CPacketComposer &PacketComposer);		// Double Packet Method 로 서버로 송신하는 함수 

	void Release();

	BOOL InsertPeer( unsigned short usPeerID, sockaddr_in peerAddr );
	BOOL DeletePeer( unsigned short usPeerID );
	BOOL GetPeerAddr( unsigned short usPeerID, sockaddr_in & outPeerAddr );
	BOOL GetLocalAddr( sockaddr_in & outLocalAddr );

	BOOL GetPacket( CPacketDecomposer & PacketDecomposer );
	BOOL GetSysPacket( CPacketDecomposer & PacketDecomposer );

	CListBuffer * GetSysBuffer() { return m_pSysBuffer; };

	BOOL SendTo( CPacketComposer & PacketComposer, LPCTSTR szIPAddr, unsigned short usPort, BOOL bIsReliable = FALSE );
	BOOL SetPeerID(unsigned short usPeerID);
	
	void SetDelaySimulateTime(DWORD dwDelaySimulateTime);
	DWORD GetDelaySimulateTime();
	DWORD GetRoundTripTime();


private:
	unsigned short		m_usPeerID;
	CPeerMap			*	m_pPeerMap;

	char				m_szServerIP[MAX_IPADDRESS_LEN + 1];
	unsigned short		m_usServerPort;

	unsigned short		m_usBindPort;

	CWSASocket		*	m_pSocket;

	CReceiver		*	m_pReceiver;
	CReliableSender	*	m_pReliableSender;

	DWORD m_dwDelaySimulateTime;

	CListBuffer * m_pSysBuffer;

	CLurkerTimer * m_pTimeStamp;

public:
	CUDPClient();
	virtual ~CUDPClient();

};

#endif // !defined(AFX_CUDPCLIENT_H__0A23071D_C9F8_4313_84AE_B2315CADBD3C__INCLUDED_)

// CTCPClient.h: interface for the CTCPClient class.
//
//////////////////////////////////////////////////////////////////////

#if !defined(AFX_CTCPCLIENT_H__D4FDEC98_898D_401F_AF4A_43793A0E4F7B__INCLUDED_)
#define AFX_CTCPCLIENT_H__D4FDEC98_898D_401F_AF4A_43793A0E4F7B__INCLUDED_

#if _MSC_VER > 1000
#pragma once
#endif // _MSC_VER > 1000


#include "TCPPacket.h"
#include "CTCPPacketCoder.h"
#include "CWSASocket.h"
#include "CListBuffer.h"
#include "CPacketDecomposer.h"
#include "CPacketComposer.h"
#include "CLockCritical.h"




class CTCPClient
{
public:	
	BOOL	GetAndSetMyIP();

	BOOL	TCPConnect(LPCTSTR szIPAddress, unsigned short usPort);
	void	TCPDisconnect();

	BOOL	Receive();

	int		Send(unsigned short  usPacketNum, unsigned short sBufLen, char* pBuffer);
	BOOL	GetPacket(unsigned short & usPacketNum, unsigned short & usPacketLen, char * pBuf );
	BOOL	GetSysPacket( CPacketDecomposer & PacketDecomposer );
	//virtual void OnReceiveFromServer(unsigned short usPacketNum, unsigned short sBufLen, char* pBuffer);

	BOOL	Initialize();
	BOOL	GetLocalAddr( sockaddr_in & outLocalAddr );



	

protected:
	void	ReleaseSocket();
	BOOL	InsertSysBuff( CPacketComposer & PacketComposer );


private:
	BOOL			m_bTCPConnected;							// TCP Socket is connected ?
	//SOCKET			m_TCPSocket;								// Socket for TCP(Server-Client)
	CWSASocket		* m_pSocket;

	char			m_szIP[MAX_IPADDRESS_LEN+1];				// IP of this system (cannot be real IP)
	unsigned short	m_usUDPPort;							// Port of UDP Socket


	BYTE			m_TCPReadBuffer[SOCK_BUFFER_LENGTH];	// Buffer receive TCP Socket
	unsigned short 	m_usTCPReadBufferCount;				// Size of Buffer received
	CLockCritical	m_LockReadBuffer;

	

	CTCPPacketCoder m_PacketCoder;					// For endcode, decode
	CListBuffer * m_pSysBuffer;
	
public:
	CTCPClient();
	virtual ~CTCPClient();

};

#endif // !defined(AFX_CTCPCLIENT_H__D4FDEC98_898D_401F_AF4A_43793A0E4F7B__INCLUDED_)

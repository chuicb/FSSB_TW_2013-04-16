// CTCPClient.cpp: implementation of the CTCPClient class.
//
//////////////////////////////////////////////////////////////////////

#include "stdafx.h"
#include "CTCPClient.h"
#include <time.h>

//////////////////////////////////////////////////////////////////////
// Construction/Destruction
//////////////////////////////////////////////////////////////////////

CTCPClient::CTCPClient()//:m_LockReadBuffer("")
{
	m_bTCPConnected			= FALSE;
	m_pSocket				= NULL;
	m_pSysBuffer			= NULL;
}

CTCPClient::~CTCPClient()
{
	ReleaseSocket();
}

void CTCPClient::ReleaseSocket()
{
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
}


BOOL CTCPClient::Initialize()
{
	ReleaseSocket();

	// Initialize TCP Socket
	m_pSocket = new CWSASocket();
	m_pSysBuffer = new CListBuffer;

	if( FALSE == m_pSocket->Create(AF_INET, SOCK_STREAM, IPPROTO_IP) ) return FALSE;

	memset(m_TCPReadBuffer, 0x00, SOCK_BUFFER_LENGTH);
	m_usTCPReadBufferCount =0;
	
	// Set IP and Port 
	GetAndSetMyIP();
	

	return TRUE;
}	

BOOL CTCPClient::Receive()
{
	if( NULL == m_pSocket ) return FALSE;

	if ( m_bTCPConnected )
	{
		// Receive and processing packet from TCP socket
		fd_set fds;
		timeval tv;
			
		FD_ZERO(&fds);
		FD_SET(m_pSocket->GetHandle(),&fds);

		tv.tv_sec =0;
		tv.tv_usec =0;

		int rc = select(0, &fds, NULL, NULL, &tv);
			
		if ( rc < 0 )
		{
			int err = GetLastError();
		}
		else if ( rc == 0 )
		{
			// Do nothing (Time Out)
		}
		else 
		{
			if ( FD_ISSET(m_pSocket->GetHandle(), &fds) )
			{
				if(m_LockReadBuffer.Lock())
				{
					int iRcvCount = ::recv(m_pSocket->GetHandle(), (char*)&m_TCPReadBuffer[m_usTCPReadBufferCount], SOCK_BUFFER_LENGTH - m_usTCPReadBufferCount, 0);
					
					if ( iRcvCount ==0 )
					{
						TCPDisconnect();
					}
					else if( iRcvCount < 0)
					{
						if(WSAGetLastError() != WSAEWOULDBLOCK)
						{
							TCPDisconnect();
						}
					}
					else
					{
						m_usTCPReadBufferCount += iRcvCount;
						//while( m_usTCPReadBufferCount >0 )
						//{
							if ( m_usTCPReadBufferCount <8 ) 
							{
								m_LockReadBuffer.Unlock();
								return TRUE;
							}
							
							if ( m_PacketCoder.DecodePacket((char*)&m_TCPReadBuffer[0], m_usTCPReadBufferCount) < 0)
							{
								TCPDisconnect();
								m_LockReadBuffer.Unlock();
								return TRUE;
							}

							unsigned short usPacketLength = *((unsigned short*) (&m_TCPReadBuffer[6]));
							
							if ( usPacketLength > m_usTCPReadBufferCount - 8 )
							{
								m_LockReadBuffer.Unlock();
								return TRUE;
							}

							//여기까지가 패킷 쌓기.

							/*
							if ( usPacketLength > 0 )
							{
								unsigned short usPacketNum  = *((unsigned short*) (&m_TCPReadBuffer[4]));
								
								OnReceiveFromServer(usPacketNum, usPacketLength, (char*)&m_TCPReadBuffer[8]);
									
								memmove(&m_TCPReadBuffer[0], &m_TCPReadBuffer[usPacketLength+8], m_usTCPReadBufferCount-(usPacketLength +8));
								memset(&m_TCPReadBuffer[m_usTCPReadBufferCount-(usPacketLength +8)], 0x00, usPacketLength +8);
								m_usTCPReadBufferCount = m_usTCPReadBufferCount - (usPacketLength +8);
							}
							else if ( usPacketLength == 0 )
							{
								unsigned short usPacketNum  = *((unsigned short*) (&m_TCPReadBuffer[4]));

								OnReceiveFromServer(usPacketNum, 0, NULL);

								memmove(&m_TCPReadBuffer[0], &m_TCPReadBuffer[8], m_usTCPReadBufferCount-8);
								memset(&m_TCPReadBuffer[m_usTCPReadBufferCount-8], 0x00, 8);
								m_usTCPReadBufferCount = m_usTCPReadBufferCount - 8;
							}
							*/
						//}
					}
					m_LockReadBuffer.Unlock();
				}
			}
		}
	}
	
	return TRUE;
}


BOOL CTCPClient::GetPacket(unsigned short & usPacketNum, unsigned short & usPacketLen, char * pBuf)
{
	BOOL bRet = TRUE;

	usPacketNum = 0;
	usPacketLen = 0;

	if(m_LockReadBuffer.Lock())
	{
		if( m_usTCPReadBufferCount > 0 )
		{
			if ( m_usTCPReadBufferCount < 8 ) bRet = FALSE;

			/*
			if ( m_PacketCoder.DecodePacket((char*)&m_TCPReadBuffer[0], m_usTCPReadBufferCount) < 0)
			{
				TCPDisconnect();
				bRet = FALSE;
			}
			*/

			unsigned short usPacketLength = *((unsigned short*) (&m_TCPReadBuffer[6]));
			if ( usPacketLength > m_usTCPReadBufferCount - 8 ) bRet = FALSE;

			if( TRUE == bRet )
			{
				unsigned short usRetPacketNum  = *((unsigned short*) (&m_TCPReadBuffer[4]));
								
				usPacketNum = usRetPacketNum;
				usPacketLen = usPacketLength;
				//*ppBuf = new char[usPacketLen];
				memcpy(pBuf, &m_TCPReadBuffer[8], usPacketLen);

				memmove(&m_TCPReadBuffer[0], &m_TCPReadBuffer[usPacketLength+8], m_usTCPReadBufferCount-(usPacketLength +8));
				memset(&m_TCPReadBuffer[m_usTCPReadBufferCount-(usPacketLength +8)], 0x00, usPacketLength +8);
				m_usTCPReadBufferCount = m_usTCPReadBufferCount - (usPacketLength +8);
			}
		}
		else
			bRet = FALSE;

		m_LockReadBuffer.Unlock();
	}

	return bRet;

}

/*
void CTCPClient::OnReceiveFromServer(unsigned short usPacketNum, unsigned short sBufLen, char* pBuffer)
{
	// Do nothing
}
*/

BOOL CTCPClient::TCPConnect(LPCTSTR szIPAddress, unsigned short usPort)
{
	if( NULL == m_pSocket )				return FALSE;

	if( INVALID_SOCKET == m_pSocket->GetHandle() )
	{
		if( FALSE == m_pSocket->Create(AF_INET, SOCK_STREAM, IPPROTO_IP) ) return FALSE;

		memset(m_TCPReadBuffer, 0x00, SOCK_BUFFER_LENGTH);
		m_usTCPReadBufferCount =0;
	}

	// Connect To Server
	if( FALSE == m_pSocket->Connect(szIPAddress, usPort) )		return FALSE;

	m_bTCPConnected = TRUE;

	return TRUE;
}

void CTCPClient::TCPDisconnect()
{
	// ShutDown
	// Close TCP Socket
	
	if ( m_bTCPConnected )
	{
		if(m_pSocket)
		{
			m_pSocket->ShutDown();
			m_pSocket->CloseSocket();
		}
		m_bTCPConnected = FALSE;

		CPacketComposer PacketComposer(0);
		PacketComposer.SetPacketType(PACKET_TYPE_DISCONN);
		InsertSysBuff(PacketComposer);
	}
}

// Send packet to Server using TCP socket
int CTCPClient::Send(unsigned short usPacketNum, unsigned short sBufLen, char* pBuffer)
{
	// Send Packet to Server (throuth TCP Socket)
	if( NULL == m_pSocket ) return FALSE;
	if( !m_bTCPConnected )	return FALSE;

	unsigned short sLength = sizeof(UINT)+sizeof(short)*2+sBufLen;
	
	char * pSndBuf = new char[sLength];

	memset(pSndBuf, 0x00, sLength);
	memcpy(pSndBuf+sizeof(UINT), &usPacketNum, sizeof(short));
	memcpy(pSndBuf+sizeof(UINT)+sizeof(short), &sBufLen, sizeof(short));
	if ( sBufLen > 0 && NULL != pBuffer ) memcpy(pSndBuf+sizeof(UINT)+sizeof(short)*2, pBuffer, sBufLen);
	
	// Insert Encript in this place!!
	m_PacketCoder.EncodePacket(pSndBuf, sLength);


	WSABUF wsaBuf;
	memset(&wsaBuf, 0, sizeof(WSABUF));
	wsaBuf.buf = pSndBuf;
	wsaBuf.len = sLength;

	DWORD dwNumOfByteSend = 0;

	if( FALSE == m_pSocket->WSASend(&wsaBuf, 1, &dwNumOfByteSend, 0, NULL, NULL) )
	{
		int err = ::WSAGetLastError();
		
		delete []pSndBuf;
		return -1;
	}

	if(dwNumOfByteSend != sLength)
	{
		int err = ::WSAGetLastError();
		delete []pSndBuf;
		return -1;
	}

	delete []pSndBuf;
	return sLength;
}


//Get Current IP, Port of this system
BOOL CTCPClient::GetAndSetMyIP()				
{
	PHOSTENT pHostEnt;
    char szHostName[50];
    
	if(gethostname(szHostName,sizeof(szHostName))!=0 && lstrcmp(szHostName,"")==0)
	{
		return FALSE;
	}
    if((pHostEnt=gethostbyname(szHostName)) == NULL)
	{
		return FALSE;
	}
    else
	{
		memcpy(m_szIP,inet_ntoa(*(struct in_addr *)pHostEnt->h_addr),MAX_IPADDRESS_LEN+1);
		return TRUE;
	}
}

BOOL CTCPClient::GetSysPacket(CPacketDecomposer & PacketDecomposer )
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

BOOL CTCPClient::InsertSysBuff( CPacketComposer & PacketComposer )
{
//	PacketComposer.SetPacketType(PACKET_TYPE_SYSTEM);
	PacketComposer.Finalize();

	if(m_pSysBuffer)
	{
		CListElement * pListElement = NULL;
		pListElement = new CListElement();
		pListElement->InitWSABuff((BYTE *)PacketComposer.GetPacketBuffer(), PacketComposer.GetPacketSize());
		if(m_pSysBuffer->PushList(pListElement))
		{
			return TRUE;
		}
	}

	return FALSE;
}


BOOL CTCPClient::GetLocalAddr( sockaddr_in & outLocalAddr )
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
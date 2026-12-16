// CUDPPacketCoder.cpp: implementation of the CUDPPacketCoder class.
//
//////////////////////////////////////////////////////////////////////

#include "stdafx.h"
#include "CUDPPacketCoder.h"

//////////////////////////////////////////////////////////////////////
// Construction/Destruction
//////////////////////////////////////////////////////////////////////

CUDPPacketCoder::CUDPPacketCoder()
{
	InitializeInstance();
}

CUDPPacketCoder::~CUDPPacketCoder()
{

}


//
//	+ : Success
//	0 : Not Complete Packet
//	- : Error
//
int CUDPPacketCoder::DecodePacket(char* pBuffer, unsigned short usBufferLen)
{

	if( usBufferLen < PACKET_HEADER_LEN)
	{
		return 0;
	}

	if(FALSE == m_bDecrypt)
	{
		return 1;
	}
	else
	{
		*((unsigned long *) (pBuffer))		^= m_Key4;//CertCode		
		*((unsigned short*) (pBuffer + 4))	^= m_Key2;//Command
		*((unsigned short*) (pBuffer + 6))	^= m_Key2;//PacketType ( Normal, Reliable, Ack )
		*((unsigned short*) (pBuffer + 8))	^= m_Key2;//PacketID
		*((unsigned long *) (pBuffer + 10)) ^= m_Key4;//SendTime
		*((unsigned short*) (pBuffer + 14)) ^= m_Key2;//PeerID
		*((unsigned short*) (pBuffer + 16)) ^= m_Key2;//DelaySimulateTime
		*((unsigned short*) (pBuffer + 18)) ^= m_Key2;//DataLength

		unsigned short usPacketLength = *((unsigned short*) (pBuffer + 18));

		if(usPacketLength > 0)
		{
			unsigned long ulRemainedPacketLength = usPacketLength;

			BYTE* pToBuf = (unsigned char*)(pBuffer + PACKET_HEADER_LEN);

			while(TRUE)
			{
				if( ulRemainedPacketLength >= 8 )
				{
					((unsigned long *) pToBuf)[0]  ^= m_Key4;
					((unsigned long *) pToBuf)[1]  ^= m_Key4;
					pToBuf += 8;
					ulRemainedPacketLength -= 8;
				}
				else if(ulRemainedPacketLength >= 4)
				{
					*((unsigned long *) pToBuf) ^= m_Key4;
					pToBuf += 4;
					ulRemainedPacketLength -= 4;
				}
				else 
				{
					switch(ulRemainedPacketLength) 
					{
						case 3:
							*((unsigned short *) pToBuf) = (unsigned short) (*((unsigned short *) pToBuf) ^ m_Key2);
							pToBuf[2] = (BYTE) (pToBuf[2] ^ m_Key3);
							break;

						case 2:
							*((unsigned short *) pToBuf) = (unsigned short) (*((unsigned short *) pToBuf) ^ m_Key2);
							break;

						case 1:
							*pToBuf = (BYTE) (*pToBuf ^ m_Key1);
							break;
					}
					break;
				}
			}
		}

		return 1;
	}
	
	return 0;
}

/*
	m_usPacketSize = PACKET_HEADER_LEN;

	*((DWORD*) m_PacketBuffer) = PACKET_CERT_CODE;
	*((unsigned short*) (m_PacketBuffer + 4)) = usCommand;	//Command
	*((unsigned short*) (m_PacketBuffer + 6)) = PACKET_TYPE_NORMAL;			//PacketType ( Normal, Reliable, Ack )
	*((unsigned short*) (m_PacketBuffer + 8)) = 0;			//PacketID
	*((DWORD *) (m_PacketBuffer + 10)) = 0;					//SendTime
	*((unsigned short*) (m_PacketBuffer + 14)) = 0;			//PeerID
	*((unsigned short*) (m_PacketBuffer + 16)) = 0;			//DelaySimulateTime
	*((unsigned short*) (m_PacketBuffer + 18)) = 0;			//DataLength
*/


void CUDPPacketCoder::EncodePacket(char* pBuffer, unsigned short usBufferLen)
{
	if(FALSE != m_bEncrypt)
	{
		*((unsigned long *) (pBuffer))		^= m_Key4;//CertCode		
		*((unsigned short*) (pBuffer + 4))	^= m_Key2;//Command
		*((unsigned short*) (pBuffer + 6))	^= m_Key2;//PacketType ( Normal, Reliable, Ack )
		*((unsigned short*) (pBuffer + 8))	^= m_Key2;//PacketID
		*((unsigned long *) (pBuffer + 10)) ^= m_Key4;//SendTime
		*((unsigned short*) (pBuffer + 14)) ^= m_Key2;//PeerID
		*((unsigned short*) (pBuffer + 16)) ^= m_Key2;//DelaySimulateTime
		*((unsigned short*) (pBuffer + 18)) ^= m_Key2;//DataLength


		/*
		pBuffer[0] = pBuffer[5];
		pBuffer[2] = pBuffer[6];
		pBuffer[6] = pBuffer[4];
		pBuffer[4] = pBuffer[7];

		pBuffer[1] = pBuffer[7];
		pBuffer[3] = pBuffer[7];
		pBuffer[5] = pBuffer[7];
		pBuffer[7] = pBuffer[7];
		*/



		UINT uiDataSize = usBufferLen - PACKET_HEADER_LEN;

		if(uiDataSize > 0)
		{
			pBuffer += PACKET_HEADER_LEN;

			while(TRUE)
			{
				if(uiDataSize >= 8) 
				{
					((unsigned long *) pBuffer)[0] ^= m_Key4;
					((unsigned long *) pBuffer)[1] ^= m_Key4;
					pBuffer += 8;
					uiDataSize -= 8;
				}
				else if(uiDataSize >= 4) 
				{
					*((unsigned long *) pBuffer) ^= m_Key4;
					pBuffer += 4;
					uiDataSize -= 4;
				}
				else 
				{
					switch(uiDataSize) 
					{
					case 3:
						*((unsigned short *) pBuffer) ^= m_Key2;
						pBuffer[2] ^= m_Key3;
						break;

					case 2:
						*((unsigned short *) pBuffer) ^= m_Key2;
						break;

					case 1:
						*pBuffer ^= m_Key1;
						break;
					}
					break;
				}
			}
		}
	}
}


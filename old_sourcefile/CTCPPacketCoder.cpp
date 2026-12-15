// CTCPPacketCoder.cpp: implementation of the CTCPPacketCoder class.
//
//////////////////////////////////////////////////////////////////////

#include "stdafx.h"
#include "CTCPPacketCoder.h"

//////////////////////////////////////////////////////////////////////
// Construction/Destruction
//////////////////////////////////////////////////////////////////////


CTCPPacketCoder::CTCPPacketCoder() : m_bEncrypt(FALSE), m_bDecrypt(FALSE),
#include "Encryption.h"
{
	srand(time(NULL));

	GenKey();
	GenClientKey();
}

CTCPPacketCoder::~CTCPPacketCoder()
{

}

//
//	+ : Success
//	0 : Not Complete Packet
//	- : Error
//
int CTCPPacketCoder::DecodePacket(char* pBuffer, unsigned short usBufferLen)
{
	if( usBufferLen < 8)
	{
		return 0;
	}

	if(FALSE == m_bDecrypt)
	{
		return 1;
	}
	else
	{
		unsigned short usPacketLength = 0;
		((unsigned char *) (&usPacketLength))[0] = pBuffer[7];
		((unsigned char *) (&usPacketLength))[1] = pBuffer[4];
		usPacketLength ^= c2_key;
		if( usPacketLength > usBufferLen - 8)
		{
			return 0;
		}

		unsigned long ulSequenceNumber = 0;
		((unsigned char *) &ulSequenceNumber)[0] = pBuffer[0];
		((unsigned char *) &ulSequenceNumber)[1] = pBuffer[3];
		((unsigned char *) &ulSequenceNumber)[2] = pBuffer[2];
		((unsigned char *) &ulSequenceNumber)[3] = pBuffer[5];
		if(FALSE == CheckTag(ulSequenceNumber))
		{
			return -1;
		}

		unsigned short usCommand = 0;
		((unsigned char *) &usCommand)[0] = pBuffer[1];
		((unsigned char *) &usCommand)[1] = pBuffer[6];
		usCommand ^= c2_key;

		memcpy(pBuffer, &ulSequenceNumber, sizeof(unsigned long));
		memcpy(pBuffer+4, &usCommand, sizeof(short));
		memcpy(pBuffer+6, &usPacketLength, sizeof(short));

		if(usPacketLength > 0)
		{
			unsigned long ulRemainedPacketLength = usPacketLength;
			BYTE* pToBuf = (unsigned char*)(pBuffer + 8);
			while(TRUE) {
				if(ulRemainedPacketLength >= 8) {
					((unsigned long *) pToBuf)[0] = ((unsigned long *) pToBuf)[0] ^ c4_key;
					((unsigned long *) pToBuf)[1] = ((unsigned long *) pToBuf)[1] ^ c4_key;
					pToBuf += 8;
					ulRemainedPacketLength -= 8;
				}
				else if(ulRemainedPacketLength >= 4) {
					*((unsigned long *) pToBuf) = *((unsigned long *) pToBuf) ^ c4_key;
					pToBuf += 4;
					ulRemainedPacketLength -= 4;
				}
				else {
					switch(ulRemainedPacketLength) {
					case 3:
						*((unsigned short *) pToBuf) = (unsigned short) (*((unsigned short *) pToBuf) ^ c2_key);
						pToBuf[2] = (BYTE) (pToBuf[2] ^ c3_key);
						break;

					case 2:
						*((unsigned short *) pToBuf) = (unsigned short) (*((unsigned short *) pToBuf) ^ c2_key);
						break;

					case 1:
						*pToBuf = (BYTE) (*pToBuf ^ c1_key);
						break;
					}

					break;
				}
			}
		}

		c1_key = (BYTE) (c1_key + c1_inc++);
		c2_key = (unsigned short) (c2_key + c2_inc++);
		c3_key = (BYTE) (c3_key + c3_inc++);
		c4_key += c4_inc++;
		return 1;
	}
}


void CTCPPacketCoder::EncodePacket(char* pBuffer, unsigned short usBufferLen)
{
	if(FALSE != m_bEncrypt)
	{
		GenTag();

		// Command
		*((unsigned short*) (pBuffer + 4)) ^= s2_key;

		// Length
		*((unsigned short*) (pBuffer + 6)) ^= s2_key;

		pBuffer[0] = pBuffer[5];
		pBuffer[2] = pBuffer[6];
		pBuffer[6] = pBuffer[4];
		pBuffer[4] = pBuffer[7];
		pBuffer[1] = ((unsigned char *) &tag)[2];
		pBuffer[3] = ((unsigned char *) &tag)[0];
		pBuffer[5] = ((unsigned char *) &tag)[3];
		pBuffer[7] = ((unsigned char *) &tag)[1];

		UINT uiDataSize = usBufferLen-8;
		if(uiDataSize > 0)
		{
			pBuffer += 8;
			while(TRUE)
			{
				if(uiDataSize >= 8) 
				{
					((unsigned long *) pBuffer)[0] ^= s4_key;
					((unsigned long *) pBuffer)[1] ^= s4_key;
					pBuffer += 8;
					uiDataSize -= 8;
				}
				else if(uiDataSize >= 4) 
				{
					*((unsigned long *) pBuffer) ^= s4_key;
					pBuffer += 4;
					uiDataSize -= 4;
				}
				else 
				{
					switch(uiDataSize) 
					{
					case 3:
						*((unsigned short *) pBuffer) ^= s2_key;
						pBuffer[2] ^= s3_key;
						break;

					case 2:
						*((unsigned short *) pBuffer) ^= s2_key;
						break;

					case 1:
						*pBuffer ^= s1_key;
						break;
					}
					break;
				}
			}
		}

		s1_key = (BYTE) (s1_key + s1_inc++);
		s2_key = (unsigned short) (s2_key + s2_inc++);
		s3_key = (BYTE) (s3_key + s3_inc++);
		s4_key += s4_inc++;
	}
}


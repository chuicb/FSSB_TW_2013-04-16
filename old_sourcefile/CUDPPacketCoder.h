// CUDPPacketCoder.h: interface for the CUDPPacketCoder class.
//
//////////////////////////////////////////////////////////////////////

#if !defined(AFX_CUDPPACKETCODER_H__9E734517_238B_4A86_926A_60CE231EB832__INCLUDED_)
#define AFX_CUDPPACKETCODER_H__9E734517_238B_4A86_926A_60CE231EB832__INCLUDED_

#if _MSC_VER > 1000
#pragma once
#endif // _MSC_VER > 1000


#include "Packet.h"

class CUDPPacketCoder  
{
private:
	unsigned char	m_Key1;
	unsigned short  m_Key2;
	unsigned char   m_Key3;
	unsigned long	m_Key4;
	unsigned long	m_Tag;

	unsigned long	m_KeySrc0;
	unsigned long	m_KeySrc1;

	unsigned long   m_shift1;	// 0 ~ 24
	unsigned long   m_shift2;	// 0 ~ 16
	unsigned long   m_shift3;	// 0 ~ 24
	unsigned long   m_shift4;	// 0 ~ 32
	unsigned long   m_shift5;	// 0 ~ 32 (c_shift4 + c_shift5 == 32)

public:
	CUDPPacketCoder();
	virtual ~CUDPPacketCoder();

	inline void InitializeInstance()
	{
		SetEncrypt(FALSE);
		SetDecrypt(FALSE);
		GenKey();
	}

	inline void SetEncrypt(BOOL bEncrypt = TRUE) { m_bEncrypt = bEncrypt; };
	inline void SetDecrypt(BOOL bDecrypt = TRUE) { m_bDecrypt = bDecrypt; };
	
	int  DecodePacket(char* pBuffer, unsigned short usBufferLen);
	void EncodePacket(char* pBuffer, unsigned short usBufferLen);

protected:
	inline void GenKey()
	{
		m_KeySrc0 = 28109;	//s key
		m_KeySrc1 = 17459;	//c key	//여기 바꾸면 키가 바뀌지..

		m_shift1 = 5;
		m_shift2 = 9;
		m_shift3 = 17;
		m_shift4 = 11;
		m_shift5 = 21;

		unsigned long KeySrc01 = m_KeySrc0 ^ m_KeySrc1;
		m_Tag = KeySrc01 ^ 0xaaaaaaaa;
		
		m_Key1 = (unsigned char) ((m_Tag >> m_shift1) & 0xff);
		m_Key2 = (unsigned short) ((m_Tag >> m_shift2) & 0xffff);
		m_Key3 = (unsigned char) ((m_Tag >> m_shift3) & 0xff);
		m_Key4 = (unsigned long) (m_Tag << m_shift4) | (m_KeySrc1 >> m_shift5);
	}

protected:
	BOOL m_bEncrypt;
	BOOL m_bDecrypt;

};

#endif // !defined(AFX_CUDPPACKETCODER_H__9E734517_238B_4A86_926A_60CE231EB832__INCLUDED_)

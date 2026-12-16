// CTCPPacketCoder.h: interface for the CTCPPacketCoder class.
//
//////////////////////////////////////////////////////////////////////

#if !defined(AFX_CTCPPACKETCODER_H__FD3A5895_BAA7_49A0_9B7F_A387F45F7ECD__INCLUDED_)
#define AFX_CTCPPACKETCODER_H__FD3A5895_BAA7_49A0_9B7F_A387F45F7ECD__INCLUDED_

#if _MSC_VER > 1000
#pragma once
#endif // _MSC_VER > 1000

class CTCPPacketCoder  
{
public:
	CTCPPacketCoder();
	virtual ~CTCPPacketCoder();

	inline void InitializeInstance()
	{

#define VARSET
#include "Encryption.h"
#undef VARSET

	SetEncrypt(FALSE);
	SetDecrypt(FALSE);
	GenKey();
	GenClientKey();
	}

	inline void SetEncrypt(BOOL bEncrypt = TRUE) { m_bEncrypt = bEncrypt; };
	inline void SetDecrypt(BOOL bDecrypt = TRUE) { m_bDecrypt = bDecrypt; };
	
	int DecodePacket(char* pBuffer, unsigned short usBufferLen);
	void EncodePacket(char* pBuffer, unsigned short usBufferLen);	

protected:

	inline void GenKey() { s_key = rand(); 	key = s_key ^ s1; key = (key << s3n) | (key >> s4n); };
	inline void GenClientKey()
	{
		c_key = rand();
	
		cs_key = c_key ^ s_key;

		c_tag = cs_key ^ 0xaaaaaaaa;
		s_tag = cs_key ^ 0x55555555;

		c1_key = (unsigned char) ((c_tag >> c_shift1) & 0xff);
		c2_key = (unsigned short) ((c_tag >> c_shift2) & 0xffff);
		c3_key = (unsigned char) ((c_tag >> c_shift3) & 0xff);
		c4_key = (unsigned long) (c_tag << c_shift4) | (c_key >> c_shift5);

		s1_key = (unsigned char) ((s_tag >> s_shift1) & 0xff);
		s2_key = (unsigned short) ((s_tag >> s_shift2) & 0xffff);
		s3_key = (unsigned char) ((s_tag >> s_shift3) & 0xff);
		s4_key = (unsigned long) (s_tag << s_shift4) | (s_key >> s_shift5);

		s_tag = cs_key & 0xfff;
		c_tag = s_tag ^ 0xccc;
	}
	inline void GenTag() { tag = cs_key ^ (++s_tag); };
	inline BOOL CheckTag(unsigned long Tag) { return (++c_tag == (Tag ^ cs_key)); };

protected:

	BOOL m_bEncrypt;
	BOOL m_bDecrypt;

protected:
#define VARDECL
#include "Encryption.h"				// Key variable declaration
#undef VARDECL
};

#endif // !defined(AFX_CTCPPACKETCODER_H__FD3A5895_BAA7_49A0_9B7F_A387F45F7ECD__INCLUDED_)

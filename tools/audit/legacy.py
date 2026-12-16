"""Read the historical comparison set, never as a replacement for the TW build."""

import re
from typing import NamedTuple

from client import ROOT, checked, require

# Git tree be559f6ef29b91d18b2abd8b54ddb892142cfe05. Verify the bytes *before* decoding.
FILES = {
    'CTCPClient.cpp': ('cp949', '0fcaaa1e3ff282868022cbf84d99d2336f9660f1219db92d5df32ba0169fc73c'),
    'CTCPClient.h': ('ascii', '1d5fde24bbb04342e11167e18803657efcadbcb76f4ef556acb77e330a48f343'),
    'CTCPPacketCoder.cpp': ('ascii', 'ba4260e98b8ddc1c48995fc529a2a0b4e901c4df0bcd797c6f4b00dc74297f7e'),
    'CTCPPacketCoder.h': ('ascii', '7c9621567fa26921ff8e559207be59108c2b2ea177291ebd6174d1e35a53d531'),
    'CUDPClient.cpp': ('cp949', 'b9ab827e399f64a1084b6de685e93866e970bf2965ff5f4f0ce36f74cb893c23'),
    'CUDPClient.h': ('cp949', '4630993fe2463c413e4c1e9d5ea27fb89e22e7a7afaefc1dffc974243d85955c'),
    'CUDPPacketCoder.cpp': ('ascii', '074eab1130198f4b5b11e90e2dd7108c20cc024d278201dec0c2f2596d61a06a'),
    'CUDPPacketCoder.h': ('cp949', '825f54c3f2d3b6ac739c8e72d7e3009caee21571814beb3d99531031fa2a9166'),
    'FSCommon.h': ('cp949', 'dc4b2a5666cfbeb7fda7c230d7e882115b28bebb5db7765b09a5d5e0ac963af1'),
    'FSGameCommon.h': ('utf-8', '2b7d2fc1875c275782c28ba94ed958d14f4f168d46e60da6fb7723f49d6ab2cd'),
    'FSLoginCommon.h': ('utf-8', '6460c6436bfd06eeeec0a032b70184c4063934d2643de64183fa8e709e39825d'),
    'FreeStyle.h': ('ascii', '1bd8791ca3e10f54284631e49bbe12c1c5ec8f3b677b1904e26b6b19ebb57980'),
    'NexusCommon.h': ('utf-8', '76d71c9a3f1b9ba45369917acf7ae6560d22aa6cc6f4daccebef6f0efb80908f'),
    'PacketDef.h': ('utf-8', '21330add05af1ba8489a5229560f1f9e7a341ee8ba11813cb744622550d8389f'),
}
HEADERS = ('FSCommon.h', 'FSGameCommon.h', 'FSLoginCommon.h', 'NexusCommon.h', 'PacketDef.h')


def artifact(name):
    encoding, digest = FILES[name]
    return checked(ROOT / 'old_sourcefile' / name, digest).decode(encoding)


class Define(NamedTuple):
    file: str
    line: int
    direction: str
    op: int
    name: str


def defines(name, text):
    """Literal, direction-prefixed macros in these five headers. No preprocessor or expression evaluation."""
    # Keep source line numbers even inside block comments. 6093//6087 is 6093, not a second ID.
    code = re.sub(r'//[^\n]*|/\*.*?\*/', lambda m: ' ' + '\n' * m[0].count('\n'), text, flags=re.DOTALL)
    for line, s in enumerate(code.split('\n'), 1):
        m = re.match(r'\s*#\s*define\s+(([A-Z]2[A-Z])_\w+)\b(.*)', s)
        if m:
            value = m[3].strip()
            require(re.fullmatch(r'0|[1-9][0-9]*', value), f'{name}:{line} non-decimal ID')
            yield Define(name, line, m[2], int(value), m[1])


def declarations():
    return [item for name in HEADERS for item in defines(name, artifact(name))]

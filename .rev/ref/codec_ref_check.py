import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import coder_ref as R
skey, ckey = 0x11223344, 0x55667788
cli = R.Coder(skey, ckey); srv_tx = R.Coder(skey, ckey); srv_rx = R.Coder(skey, ckey)
print("keyreq", R.make_keyreq(skey, ckey).hex())
print("hello", R.plain_frame(10).hex())
for i in range(12):
    num = 1000 + i; n = (i * 3) % 17
    pay = bytes((i * 7 + j) & 0xff for j in range(n))
    fr = cli.encode_h2c(num, pay)
    print("h2c", fr.hex())
    assert srv_tx.peek_h2c(fr) == len(fr) and srv_tx.decode_h2c(fr) == (num, pay)
    num2 = 2000 + i; n2 = (i * 5) % 23
    pay2 = bytes((i * 11 + j * 3) & 0xff for j in range(n2))
    fr2 = srv_rx.encode_c2h(num2, pay2)
    print("c2h", fr2.hex())
    assert cli.peek_c2h(fr2) == len(fr2) and cli.decode_c2h(fr2) == (num2, pay2)
print("OK")

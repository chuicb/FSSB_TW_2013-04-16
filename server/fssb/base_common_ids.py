# -*- coding: utf-8 -*-
"""Base-class common packet ids - CInterfaceLayer::sub_5ECE70.

These are the ids every interface inherits.  sub_5E77E0, the receive loop,
calls them in TWO stages:

    sub_5ECE70(this, id, payload, len);          <- this file, layer 1
    (*this)[172](this, id, payload, len);        <- layer 2, the per-layer table
    if (*(this + 160) != 0) break;               <- layer 1 claimed it, stop

So an id that appears BOTH here and in the lobby/room table gets handled twice
unless layer 1 sets the flag.  Seven ids are in that situation: 1004, 1501,
3514, 5504, 6077, 6084, 8280.

Thirty ids exist ONLY here - no lobby table, no room table, no tournament
table, and not in sub_5EB290's 66.  A server that ignores this table will leave
those packets unanswered.

sub_5ECE70 is a binary-search switch (cmp/je pairs with cmp/jg pivots), which
is why a naive "collect every cmp immediate" scan over-reports: the pivots
6757 and 5314 are not cases.  Only cmp immediately followed by je counts.

Generated from analysis/base_common_dispatch.json.
"""

#: ids handled by the base-class common handler, layer 1 of the dispatch
HANDLERS = {
    1004  : 'sub_5F0CD0',
    1302  : 'sub_5F5080',
    1501  : 'sub_602840',
    1502  : 'sub_602DA0',
    1503  : 'sub_602ED0',
    3514  : 'sub_5EDA10',
    3515  : 'sub_602980',
    5314  : 'sub_601480',
    5504  : 'sub_5F5F60',
    5552  : 'sub_5E7E20',
    5562  : 'sub_5F15E0',
    6056  : 'sub_5ECBA0',
    6077  : 'sub_5F5110',
    6084  : 'sub_5EE440',
    6110  : 'sub_5F4120',
    6122  : 'sub_5E9510',
    6300  : 'sub_5FC870',
    6315  : 'sub_5EEA30',
    6352  : 'sub_5E9320',
    6381  : 'sub_5F8090',
    6383  : 'sub_5F8190',
    6751  : 'sub_5FD5A0',
    6753  : 'sub_5FD970',
    6757  : 'sub_5FDB60',
    8280  : 'sub_5EE800',
    8713  : 'sub_5F0850',
    8719  : 'sub_5F51B0',
    8725  : 'sub_5EE440',
    8727  : 'sub_5EE6F0',
    8805  : 'sub_4562C0',
    9366  : 'sub_5FBEB0',
    9445  : 'sub_5FF820',
    9450  : 'sub_602930',
    10023 : 'sub_5F1830',
    10024 : 'sub_5F1BF0',
    15005 : 'sub_5F4290',
    15006 : 'sub_5F4800',
    15010 : 'sub_5F4970',
}

ALL = frozenset(HANDLERS)


def handler(packet_id):
    """Callee for an id handled at the base-class layer, or None."""
    return HANDLERS.get(packet_id)


def is_base_common(packet_id):
    return packet_id in HANDLERS

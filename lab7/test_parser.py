# Регресійні тести парсера (DR-01: одиниці виміру не враховувались)
import pytest

import parser

OUTPUT = """\
Connecting to host 10.0.0.1, port 5201
[  5] local 10.0.0.10 port 48852 connected to 10.0.0.1 port 5201
[ ID] Interval           Transfer     Bitrate         Retr  Cwnd
[  5]   0.00-1.00   sec  1.10 GBytes  9.47 Gbits/sec   45    328 KBytes
[  5]   1.00-2.00   sec   114 MBytes   960 Mbits/sec    0    300 KBytes
[  5]   2.00-3.00   sec   256 KBytes  2.09 Mbits/sec   14   1.50 MBytes
[  5]   3.00-4.00   sec  0.00 Bytes  0.00 bits/sec    0   11.3 KBytes
- - - - - - - - - - - - - - - - - - - - - - - - -
[ ID] Interval           Transfer     Bitrate         Retr
[  5]   0.00-4.00   sec  1.21 GBytes  2.61 Gbits/sec   59             sender
[  5]   0.00-4.00   sec  1.21 GBytes  2.61 Gbits/sec                  receiver
"""


def test_only_interval_lines_are_parsed():
    result = parser.parser(OUTPUT)
    assert [v['Interval'] for v in result] == \
        ['0.00-1.00', '1.00-2.00', '2.00-3.00', '3.00-4.00']


@pytest.mark.parametrize('index, transfer, bitrate, cwnd', [
    (0, 1126.4, 9470.0, 328.0),   # GBytes, Gbits/sec
    (1, 114.0, 960.0, 300.0),     # MBytes, Mbits/sec
    (2, 0.25, 2.09, 1536.0),      # KBytes, Cwnd у MBytes
    (3, 0.0, 0.0, 11.3),          # Bytes, bits/sec
])
def test_units_are_normalized(index, transfer, bitrate, cwnd):
    value = parser.parser(OUTPUT)[index]
    assert value['Transfer'] == transfer      # MBytes
    assert value['Bitrate'] == bitrate        # Mbits/sec
    assert value['Cwnd'] == cwnd              # KBytes

import re

"""
Парсер виводу iperf3-клієнта.
Регулярний вираз відсіює всі непотрібні рядки виводу й залишає тільки рядки
інтервалів трафіку (з колонками Retr та Cwnd). Значення приводяться до єдиних
одиниць: Transfer - MBytes, Bitrate - Mbits/sec, Cwnd - KBytes (DR-01).
"""
REGEXP = (r'\[\s*[0-9]+\]\s*([0-9\.]+-[0-9\.]+)\s*sec'
          r'\s*([0-9\.]+)\s*([KMGT]?)Bytes'
          r'\s*([0-9\.]+)\s*([KMGT]?)bits/sec'
          r'\s*([0-9]+)'
          r'\s*([0-9\.]+)\s*([KMGT]?)Bytes')
KEYS = ('Interval', 'Transfer', 'Bitrate', 'Retr', 'Cwnd')

# iperf3: байти рахуються в степенях 1024, біти - в степенях 1000
BYTES = {'': 1 / 1024 ** 2, 'K': 1 / 1024, 'M': 1, 'G': 1024, 'T': 1024 ** 2}
BITS = {'': 1e-6, 'K': 1e-3, 'M': 1, 'G': 1e3, 'T': 1e6}


def parser(output):
    """
    :param output: вивід iperf3-клієнта (str)
    :return: список словників, наприклад
             {'Interval': '1.00-2.00', 'Transfer': 114.0, 'Bitrate': 960.0,
              'Retr': 0.0, 'Cwnd': 300.0}
    """
    result = []
    for match in re.finditer(REGEXP, output):
        interval, tr, tr_u, br, br_u, retr, cwnd, cwnd_u = match.groups()
        values = (
            interval,
            round(float(tr) * BYTES[tr_u], 2),
            round(float(br) * BITS[br_u], 2),
            float(retr),
            round(float(cwnd) * BYTES[cwnd_u] * 1024, 2),
        )
        result.append(dict(zip(KEYS, values)))
    return result

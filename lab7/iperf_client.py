# Частина 1. Підключення iperf3-клієнта до сервера за допомогою subprocess
# Імпортуємо необхідний модуль для виконання Linux-команд із скрипта
import subprocess
import sys

import parser

"""
IP-адреса iperf3-сервера (PC1). У цій частині сервер піднімаємо вручну
через термінал командою: iperf3 -s
"""
server_ip = '10.0.0.1'

MIN_TRANSFER = 2    # MBytes
MIN_BITRATE = 20    # Mbits/sec


def client(server_ip):
    """
    Запускає iperf3-клієнт через subprocess.Popen та повертає вивід і помилку.

    :param server_ip: адреса сервера, до якого підключається клієнт
    :return: кортеж (stdout, stderr)
    """
    process = subprocess.Popen(
        ['iperf3', '-c', server_ip, '-i', '1'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    output, error = process.communicate()
    return output, error


if __name__ == '__main__':
    if len(sys.argv) > 1:
        server_ip = sys.argv[1]

    result, error = client(server_ip)

    # Якщо є помилка підключення - виводимо її та завершуємо скрипт
    if error:
        print(error)
        sys.exit(1)

    result_list = parser.parser(result)
    print(f'Отримано інтервалів: {len(result_list)}')
    print(f'Інтервали з Transfer > {MIN_TRANSFER} MBytes '
          f'та Bitrate > {MIN_BITRATE} Mbits/sec:')
    for value in result_list:
        if value['Transfer'] > MIN_TRANSFER and value['Bitrate'] > MIN_BITRATE:
            print(value)

import subprocess
import time

import paramiko
import pytest

# Дані сервера (PC1) для підключення по ssh та підняття iperf3-сервера
server_ip = '10.0.0.1'
username = 'root'
password = 'qa2026'
port = 5201


def pytest_addoption(parser):
    """Параметри запуску, щоб змінювати пороги без редагування коду."""
    parser.addoption('--server-ip', default=server_ip, help='IP iperf3-сервера')
    parser.addoption('--duration', default=10, type=int, help='тривалість тесту, с')
    parser.addoption('--min-transfer', default=2.0, type=float, help='мін. Transfer, MBytes')
    parser.addoption('--min-bitrate', default=20.0, type=float, help='мін. Bitrate, Mbits/sec')


@pytest.fixture
def thresholds(request):
    return (request.config.getoption('--min-transfer'),
            request.config.getoption('--min-bitrate'))


@pytest.fixture(scope='function')
def server(request):
    """
    Підключаємося до сервера по ssh (paramiko) та піднімаємо iperf3-сервер.
    Код після yield - teardown: зупиняємо iperf3 і закриваємо ssh-з'єднання.

    :return: повідомлення про помилку від сервера, якщо таке є
    """
    ip = request.config.getoption('--server-ip')
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(ip, username=username, password=password, timeout=5)

    # -s сервер, -1 обслужити одного клієнта й завершитися
    ssh.exec_command(f'nohup iperf3 -s -1 -p {port} > /tmp/iperf3_server.log 2>&1 &')

    # Чекаємо, поки сервер почне слухати порт (до 5 с)
    error = ''
    for _ in range(10):
        _, stdout, _ = ssh.exec_command(f"ss -ltn 'sport = :{port}' | grep -c LISTEN")
        if stdout.read().decode().strip() not in ('', '0'):
            break
        time.sleep(0.5)
    else:
        _, stdout, _ = ssh.exec_command('cat /tmp/iperf3_server.log')
        error = stdout.read().decode() or 'iperf3 server is not listening'

    yield error

    ssh.exec_command(f'pkill -f "iperf3 -s -1 -p {port}"')
    ssh.close()


@pytest.fixture(scope='function')
def client(request, server):
    """
    Підключаємося до iperf3-сервера через subprocess та повертаємо вивід і помилку.

    :param server: фікстура сервера (повертає помилку сервера)
    :return: (stdout, stderr) iperf3-клієнта
    """
    ip = request.config.getoption('--server-ip')
    duration = request.config.getoption('--duration')
    process = subprocess.Popen(
        ['iperf3', '-c', ip, '-p', str(port), '-t', str(duration), '-i', '1'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    output, error = process.communicate(timeout=duration + 20)
    return output, server + error

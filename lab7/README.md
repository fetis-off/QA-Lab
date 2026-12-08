# Лабораторна робота №7 — Pytest + iperf3

Автоматизований тест пропускної здатності мережі PC2 → PC1 за допомогою iperf3.

| Файл | Призначення |
|---|---|
| `iperf_client.py` | Частина 1: запуск iperf3-клієнта через `subprocess.Popen`, парсинг і фільтрація інтервалів |
| `parser.py` | Парсер виводу iperf3 (`re`), нормалізація одиниць: MBytes, Mbits/sec, KBytes |
| `conftest.py` | Фікстури `server` (ssh/paramiko, підняття `iperf3 -s`) та `client` (subprocess) |
| `iperf_test.py` | Тест: немає помилки клієнта, у кожному інтервалі Transfer > 2 MBytes і Bitrate > 20 Mbits/sec |
| `test_parser.py` | Регресійні юніт-тести парсера (DR-01) |

```bash
pip install -r requirements.txt
python3 iperf_client.py 10.0.0.1          # частина 1 (сервер піднято вручну: iperf3 -s)
pytest -v                                 # частина 2
pytest iperf_test.py -v --min-bitrate 1000   # негативний кейс
```

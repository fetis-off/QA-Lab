# Імпортуємо модуль, у якому написаний парсер
import parser


class TestSuite:

    def test_iperf3_client_connection(self, client, thresholds):
        """
        Перевіряємо пропускну здатність: за виводом iperf3-клієнта переконуємося,
        що в кожному інтервалі Transfer > 2 MBytes та Bitrate > 20 Mbits/sec.
        Перед цим перевіряємо, що клієнт не повертає помилку (stderr порожній).

        :param client: фікстура клієнта
        :param thresholds: (мін. Transfer, мін. Bitrate)
        """
        result, error = client
        min_transfer, min_bitrate = thresholds

        assert not error, f'iperf3 error: {error}'

        intervals = parser.parser(result)
        assert intervals, 'Не знайдено жодного інтервалу у виводі iperf3'

        for value in intervals:
            assert value['Transfer'] > min_transfer, \
                f"{value['Interval']}: Transfer {value['Transfer']} <= {min_transfer} MBytes"
            assert value['Bitrate'] > min_bitrate, \
                f"{value['Interval']}: Bitrate {value['Bitrate']} <= {min_bitrate} Mbits/sec"

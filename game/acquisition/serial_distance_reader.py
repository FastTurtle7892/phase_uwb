"""
SerialDistanceReader — DistanceReader의 실HW 구현체.

원본 uart2ros.py(SerialDataPublisher)가 4개의 USB 시리얼 포트에서
"라벨|거리" 형식의 줄을 읽어 파싱하던 로직을 그대로 복원했다. 원본과 다른
점은, 읽은 값을 ROS2 토픽으로 직접 발행하지 않고 read_distances()를 통해
호출자(publisher_main.py)에게 돌려준다는 것 뿐이다 - 발행 프로토콜 선택은
transport/ 쪽 책임으로 분리했다.

주의: 하드웨어(nRF52840 + DW3000 x4)를 반납한 상태라 이 클래스는 현재
실행 검증이 불가능하다. 원본 로직 그대로 복원한 코드이며, 포트 경로/보드레이트는
실제 장비 구성에 맞게 조정하면 된다.

pyserial 설치 필요: pip install pyserial
"""

import threading
import time
from typing import List, Optional

import serial

from acquisition.distance_reader import DistanceReader

# 원본 uart2ros.py와 동일한 시리얼 포트 설정
COM_PORTS = ['/dev/ttyACM0', '/dev/ttyACM2', '/dev/ttyACM4', '/dev/ttyACM6']
BAUD_RATE = 1000000


class SerialDistanceReader(DistanceReader):
    def __init__(self, com_ports=None, baud_rate=BAUD_RATE):
        self._com_ports = com_ports or COM_PORTS
        self._baud_rate = baud_rate
        self._serial_objs = []
        self._distances = [0.0] * len(self._com_ports)
        self._lock = threading.Lock()
        self._threads = []
        self._running = False

    def start(self) -> None:
        self._serial_objs = [
            serial.Serial(port, self._baud_rate, timeout=1) for port in self._com_ports
        ]
        self._running = True
        for idx, serial_obj in enumerate(self._serial_objs):
            t = threading.Thread(target=self._read_from_port, args=(serial_obj, idx), daemon=True)
            t.start()
            self._threads.append(t)
        print(f"[SerialDistanceReader] Reading from {self._com_ports}")

    def _read_from_port(self, serial_obj, idx):
        # 원본 read_from_port()와 동일: "..|거리" 형식 파싱, 실패 시 경고만 남기고 계속
        while self._running:
            if serial_obj.in_waiting > 0:
                data_line = serial_obj.readline().decode('utf-8').strip()
                try:
                    distance = float(data_line.split('|')[1])
                    with self._lock:
                        self._distances[idx] = distance
                except ValueError:
                    print(f"[SerialDistanceReader] Send Wrong Data: {data_line}")
            time.sleep(0.01)

    def read_distances(self) -> Optional[List[float]]:
        with self._lock:
            return self._distances.copy()

    def stop(self) -> None:
        self._running = False
        for s in self._serial_objs:
            s.close()

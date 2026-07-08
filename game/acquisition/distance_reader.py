"""
DistanceReader 추상 인터페이스

거리 데이터를 "어디서 얻는가"를 추상화한다. transport/의 DistancePublisher/
DistanceSource(그 데이터를 어떤 프로토콜로 주고받는가)와는 완전히 다른 축의
관심사다.

- SerialDistanceReader : 실제 UWB 하드웨어(4개 앵커)를 USB 시리얼로 읽는다.
  원본 uart2ros.py(SerialDataPublisher)의 시리얼 읽기 로직을 그대로 가져오되,
  ROS2 발행 부분은 뗐다 (그건 transport/ros2_distance_publisher.py가 담당).
- MockDistanceReader : 하드웨어 없이, 키보드로 조작하는 가상 태그 위치를
  기준으로 거리를 역산해서 만든다 (지금까지의 mock_uwb_publisher.py 로직).

publisher_main.py는 settings.ACQUISITION_MODE 값 하나로 둘 중 하나를 선택하고,
어느 쪽이든 동일한 read_distances() 호출만으로 사용한다.
"""

from abc import ABC, abstractmethod
from typing import List, Optional


class DistanceReader(ABC):
    @abstractmethod
    def start(self) -> None:
        """읽기 준비 (포트 오픈, 창 생성 등)."""
        raise NotImplementedError

    @abstractmethod
    def read_distances(self) -> Optional[List[float]]:
        """현재 시점의 거리 배열(앵커 개수만큼)을 반환. 아직 없으면 None."""
        raise NotImplementedError

    @abstractmethod
    def stop(self) -> None:
        """리소스 정리 (포트 닫기, 창 닫기 등)."""
        raise NotImplementedError

    def should_quit(self) -> bool:
        """종료 요청 여부. 키보드 조작 등 UI가 있는 구현체만 의미 있게 오버라이드한다."""
        return False


def create_distance_reader(kind: str) -> DistanceReader:
    """transport의 create_distance_source()/create_distance_publisher()와 동일한 팩토리 패턴."""
    kind = (kind or "").lower()
    if kind == "mock":
        from acquisition.mock_distance_reader import MockDistanceReader
        return MockDistanceReader()
    elif kind == "serial":
        from acquisition.serial_distance_reader import SerialDistanceReader
        return SerialDistanceReader()
    else:
        raise ValueError(f"Unknown DistanceReader kind: {kind!r} (use 'mock' or 'serial')")

"""
DistancePublisher 추상 인터페이스

거리 데이터를 "내보내는(발행)" 쪽을 추상화한다. DistanceSource(받는 쪽,
uwb.py의 Distance2Coord가 사용)와 정확히 대칭되는 구조다.

이 인터페이스는 publisher_main.py에서 사용된다. "거리 데이터가 어디서
오는가"(acquisition/: 실HW 시리얼 읽기 vs 키보드 조작 모의데이터)와 "그 데이터를
어떤 프로토콜로 내보내는가"(MQTT vs ROS2)는 서로 다른 관심사이며, 이 인터페이스는
후자만 담당한다. 덕분에 데이터 소스(acquisition/)만 교체하면 되고, 발행
프로토콜 선택 로직은 그대로 재사용된다.
"""

from abc import ABC, abstractmethod
from typing import List


class DistancePublisher(ABC):
    @abstractmethod
    def start(self) -> None:
        """발행 준비 (연결, 노드 생성 등)."""
        raise NotImplementedError

    @abstractmethod
    def publish(self, distances: List[float]) -> None:
        """거리 배열(앵커 개수만큼)을 한 번 발행한다."""
        raise NotImplementedError

    @abstractmethod
    def stop(self) -> None:
        """리소스 정리."""
        raise NotImplementedError


def create_distance_publisher(kind: str) -> DistancePublisher:
    """distance_source.create_distance_source()와 동일한 팩토리 패턴."""
    kind = (kind or "").lower()
    if kind == "mqtt":
        from transport.mqtt_distance_publisher import MqttDistancePublisher
        return MqttDistancePublisher()
    elif kind == "ros2":
        from transport.ros2_distance_publisher import Ros2DistancePublisher
        return Ros2DistancePublisher()
    else:
        raise ValueError(f"Unknown DistancePublisher kind: {kind!r} (use 'mqtt' or 'ros2')")

"""
DistanceSource 추상 인터페이스

여러 UWB 앵커로부터 오는 '거리 배열' 데이터가 어디서(ROS2 실하드웨어 / MQTT 모의데이터)
오는지를 추상화한다. Distance2Coord(트릴래터레이션 + 칼만필터)는 이 인터페이스에만
의존하고, 데이터가 ROS2 topic에서 오는지 MQTT topic에서 오는지 전혀 모른다.

RobotPal의 NetworkTransport(Connect/Send/Disconnect 인터페이스 + TcpNetworkTransport/
WebSocketTransport 구현체 + Create() 팩토리)와 완전히 동일한 의도의 구조다:
  - SOLID의 의존성 역전 원칙(DIP): 상위 모듈(Distance2Coord)이 하위 구현체가 아니라
    추상화에 의존한다.
  - Strategy/Bridge 패턴: 동작(데이터 획득 방식)을 인터페이스 뒤로 숨겨 런타임에 교체한다.
"""

from abc import ABC, abstractmethod
from typing import Callable, List, Optional


class DistanceSource(ABC):
    @abstractmethod
    def set_on_distances(self, callback: Callable[[List[float]], None]) -> None:
        """새로운 거리 데이터(4개 앵커 기준 리스트)가 도착할 때마다 호출될 콜백 등록."""
        raise NotImplementedError

    @abstractmethod
    def start(self) -> None:
        """데이터 수신 시작 (연결, 백그라운드 스레드/spin 등 필요한 초기화)."""
        raise NotImplementedError

    @abstractmethod
    def stop(self) -> None:
        """리소스 정리 (연결 해제, 스레드/노드 종료 등)."""
        raise NotImplementedError


def create_distance_source(kind: str) -> DistanceSource:
    """
    RobotPal의 NetworkTransport::Create() 팩토리와 동일한 역할.
    kind별로 필요한 모듈만 그 시점에 import하므로, 예를 들어 ROS2가 설치되지 않은
    환경이라도 kind="mqtt"만 쓴다면 아무 문제 없이 동작한다 (ros2_distance_source.py는
    아예 import되지 않음).
    """
    kind = (kind or "").lower()
    if kind == "mqtt":
        from transport.mqtt_distance_source import MqttDistanceSource
        return MqttDistanceSource()
    elif kind == "ros2":
        from transport.ros2_distance_source import Ros2DistanceSource
        return Ros2DistanceSource()
    else:
        raise ValueError(f"Unknown DistanceSource kind: {kind!r} (use 'mqtt' or 'ros2')")

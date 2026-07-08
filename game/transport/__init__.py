"""
transport 패키지 — 거리 데이터의 전송 프로토콜(MQTT/ROS2) 추상화 계층.

- distance_source.py    : 받는 쪽 인터페이스 + 팩토리 (uwb.py의 Distance2Coord가 사용)
- distance_publisher.py : 보내는 쪽 인터페이스 + 팩토리 (publisher_main.py가 사용)
- mqtt_*, ros2_*         : 각각의 구현체 (settings.UWB_TRANSPORT 값으로 선택됨)

바깥에서는 아래처럼 짧게 import해서 쓸 수 있다:
    from transport import create_distance_source, create_distance_publisher
"""

from transport.distance_source import DistanceSource, create_distance_source
from transport.distance_publisher import DistancePublisher, create_distance_publisher

__all__ = [
    "DistanceSource",
    "create_distance_source",
    "DistancePublisher",
    "create_distance_publisher",
]

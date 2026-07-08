"""
Ros2DistanceSource — DistanceSource의 ROS2 구현체 (실 UWB 하드웨어 경로).

원본(uart2ros.py가 4개 앵커 시리얼 데이터를 'dist_data' ROS2 토픽으로 발행하던 방식)과
동일한 프로토콜로 구독한다. 하드웨어 반납 이후 이 클래스 자체를 실행 검증할 방법은
없지만, refactoring 브랜치의 원본 로직을 새 인터페이스에 맞춰 그대로
옮겨왔다. RobotPal의 TcpNetworkTransport(Desktop 구현체)에 대응한다.

주의: 이 모듈은 최상단에서 rclpy를 import하므로, ROS2가 설치되지 않은 환경에서는
이 모듈 자체를 import하면 실패한다. distance_source.create_distance_source()는
kind="ros2"를 선택했을 때만 이 모듈을 import하므로, kind="mqtt"만 쓰는 한
문제되지 않는다.
"""

import threading
from typing import Callable, List, Optional

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray

from transport.distance_source import DistanceSource


class _DistDataNode(Node):
    def __init__(self, on_distances: Callable[[List[float]], None]):
        super().__init__('distance_coord_source')
        self._on_distances = on_distances
        self.create_subscription(Float32MultiArray, 'dist_data', self._callback, 10)

    def _callback(self, msg):
        if self._on_distances:
            self._on_distances(list(msg.data))


class Ros2DistanceSource(DistanceSource):
    def __init__(self):
        self._callback: Optional[Callable[[List[float]], None]] = None
        self._node: Optional[_DistDataNode] = None
        self._spin_thread: Optional[threading.Thread] = None

    def set_on_distances(self, callback: Callable[[List[float]], None]) -> None:
        self._callback = callback

    def start(self) -> None:
        rclpy.init()
        self._node = _DistDataNode(self._on_msg)
        # rclpy.spin()은 블로킹 호출이라 game.py의 렌더 루프와 병행하려면
        # 별도 스레드에서 돌려야 한다 (원본에선 rclpy.spin_once를 게임 루프 안에서 불렀지만,
        # 이 구현체는 인터페이스 상 자체적으로 데이터를 수신해야 하므로 스레드로 분리).
        self._spin_thread = threading.Thread(target=rclpy.spin, args=(self._node,), daemon=True)
        self._spin_thread.start()

    def _on_msg(self, distances: List[float]) -> None:
        if self._callback:
            self._callback(distances)

    def stop(self) -> None:
        if self._node is not None:
            self._node.destroy_node()
        rclpy.shutdown()

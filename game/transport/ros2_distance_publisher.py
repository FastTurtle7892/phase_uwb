"""
Ros2DistancePublisher — DistancePublisher의 ROS2 구현체.

원본 uart2ros.py(SerialDataPublisher)가 'dist_data' 토픽에 Float32MultiArray로
발행하던 것과 동일한 프로토콜이다. 원본과 다른 점은, 시리얼 포트를 직접 읽는
대신 이 클래스는 순수하게 "발행"만 담당하고 데이터 자체는 호출자(publisher_main.py,
acquisition/의 SerialDistanceReader 또는 MockDistanceReader)가 만들어서 넘겨준다는
것 뿐이다 (관심사 분리).

발행 전용 노드라 구독/콜백이 없고, 따라서 rclpy.spin()이 필요 없다.
"""

from typing import List

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray

from transport.distance_publisher import DistancePublisher


class _DistDataPublisherNode(Node):
    def __init__(self):
        super().__init__('mock_distance_publisher')
        self.publisher_ = self.create_publisher(Float32MultiArray, 'dist_data', 10)

    def publish_distances(self, distances: List[float]) -> None:
        msg = Float32MultiArray()
        msg.data = list(distances)
        self.publisher_.publish(msg)


class Ros2DistancePublisher(DistancePublisher):
    def __init__(self):
        self._node = None

    def start(self) -> None:
        rclpy.init()
        self._node = _DistDataPublisherNode()
        print("[Ros2DistancePublisher] Publishing to ROS2 topic 'dist_data'")

    def publish(self, distances: List[float]) -> None:
        if self._node is not None:
            self._node.publish_distances(distances)

    def stop(self) -> None:
        if self._node is not None:
            self._node.destroy_node()
        rclpy.shutdown()

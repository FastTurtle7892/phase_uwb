import threading
import numpy as np
import math
from filterpy.kalman import KalmanFilter
from settings import ANCHORS
from transport.distance_source import DistanceSource

# Initialize Kalman Filter for 3D
kf = KalmanFilter(dim_x=6, dim_z=3)
kf.x = np.array([0, 0, 0, 0, 0, 0])  # Initial state [x, y, z, vx, vy, vz]
kf.F = np.array([[1, 0, 0, 1, 0, 0],  # State transition matrix
                 [0, 1, 0, 0, 1, 0],
                 [0, 0, 1, 0, 0, 1],
                 [0, 0, 0, 1, 0, 0],
                 [0, 0, 0, 0, 1, 0],
                 [0, 0, 0, 0, 0, 1]])
kf.H = np.array([[1, 0, 0, 0, 0, 0],  # Measurement function
                 [0, 1, 0, 0, 0, 0],
                 [0, 0, 1, 0, 0, 0]])
kf.P *= 1000.0  # Covariance matrix
kf.R = np.eye(3) * 1  # Measurement noise
kf.Q = np.eye(6) * 0.1  # Process noise


class Distance2Coord:
    """
    거리 배열 -> 2D/3D 좌표 변환기 (최소자승 트릴래터레이션 + 칼만 필터).

    데이터가 어디서 오는지(ROS2 실하드웨어 / MQTT 모의데이터)는 전혀 모르고,
    생성자로 주입받은 DistanceSource 인터페이스에만 의존한다 (의존성 역전 원칙).
    RobotPal의 NetworkEngine이 NetworkTransport 인터페이스에만 의존하던 구조와 동일.
    """

    def __init__(self, source: DistanceSource):
        self.filtered_position = None
        self._lock = threading.Lock()

        self.source = source
        self.source.set_on_distances(self._on_distances)
        self.source.start()

    def _on_distances(self, distances):
        position = self.calculate_position(distances)
        if position:
            with self._lock:
                self.filtered_position = self.tuned_position(position)

    def calculate_position(self, distances):
        x1, y1 = ANCHORS[0]
        A = []
        B = []

        for i in range(1, len(ANCHORS)):
            x2, y2 = ANCHORS[i]
            d1 = distances[0]
            d2 = distances[i]

            A.append([2 * (x2 - x1), 2 * (y2 - y1)])
            B.append(d1 ** 2 - d2 ** 2 - x1 ** 2 + x2 ** 2 - y1 ** 2 + y2 ** 2)

        A = np.array(A)
        B = np.array(B).reshape(-1, 1)

        position = np.linalg.lstsq(A, B, rcond=None)[0]
        x = position[0, 0]
        y = position[1, 0]
        z = 0

        for i in range(0, len(ANCHORS)):
            x_i, y_i = ANCHORS[i]
            z = z + math.sqrt(max(0, distances[i] ** 2 - (x - x_i) ** 2))

        z = z / len(ANCHORS)

        return x, y, z

    def tuned_position(self, position):
        kf.predict()
        kf.update(np.array(position))

        return kf.x[:3]

    def disconnect(self):
        self.source.stop()

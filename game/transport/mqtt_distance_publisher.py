"""
MqttDistancePublisher — DistancePublisher의 MQTT 구현체.

publisher_main.py가 acquisition/(mock 또는 실HW)로부터 받은 거리 배열을
JSON으로 감싸 MQTT 토픽에 발행한다. mqtt_distance_source.py(구독측)와
같은 payload 스키마({"distances": [...], "t": ...})를 사용한다.
"""

import json
import time
from typing import List

import paho.mqtt.client as mqtt

from transport.distance_publisher import DistancePublisher
from settings import MQTT_BROKER, MQTT_PORT, MQTT_TOPIC_DIST


class MqttDistancePublisher(DistancePublisher):
    def __init__(self, broker: str = MQTT_BROKER, port: int = MQTT_PORT, topic: str = MQTT_TOPIC_DIST):
        self._broker = broker
        self._port = port
        self._topic = topic
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

    def start(self) -> None:
        self.client.connect(self._broker, self._port, keepalive=30)
        self.client.loop_start()
        print(f"[MqttDistancePublisher] Publishing to {self._broker}:{self._port} / '{self._topic}'")

    def publish(self, distances: List[float]) -> None:
        payload = json.dumps({"distances": distances, "t": time.time()})
        self.client.publish(self._topic, payload, qos=0)

    def stop(self) -> None:
        self.client.loop_stop()
        self.client.disconnect()

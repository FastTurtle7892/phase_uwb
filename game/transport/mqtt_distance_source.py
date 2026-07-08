"""
MqttDistanceSource — DistanceSource의 MQTT 구현체 (하드웨어 반납 이후 모의데이터 데모용).

publisher_main.py가 발행하는 {"distances": [d0, d1, d2, d3]} 페이로드를 구독해서
콜백으로 넘겨준다. RobotPal의 WebSocketTransport(Web/Emscripten 구현체)에 대응한다.
"""

import json
from typing import Callable, List, Optional

import paho.mqtt.client as mqtt

from transport.distance_source import DistanceSource
from settings import MQTT_BROKER, MQTT_PORT, MQTT_TOPIC_DIST


class MqttDistanceSource(DistanceSource):
    def __init__(self, broker: str = MQTT_BROKER, port: int = MQTT_PORT, topic: str = MQTT_TOPIC_DIST):
        self._broker = broker
        self._port = port
        self._topic = topic
        self._callback: Optional[Callable[[List[float]], None]] = None

        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message

    def set_on_distances(self, callback: Callable[[List[float]], None]) -> None:
        self._callback = callback

    def start(self) -> None:
        self.client.connect(self._broker, self._port, keepalive=30)
        self.client.loop_start()  # 백그라운드 스레드에서 네트워크 루프 처리

    def stop(self) -> None:
        self.client.loop_stop()
        self.client.disconnect()

    def _on_connect(self, client, userdata, flags, reason_code, properties=None):
        print(f"[MQTT] Connected to broker (rc={reason_code}), subscribing '{self._topic}'")
        client.subscribe(self._topic, qos=0)

    def _on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode("utf-8"))
            distances = payload["distances"]
        except (json.JSONDecodeError, KeyError, UnicodeDecodeError) as e:
            print(f"[MQTT] Bad payload, skip: {e}")
            return

        if self._callback:
            self._callback(distances)

"""
publisher_main.py — 거리 데이터 발행 진입점 (구 mock_uwb_publisher.py).

"거리 데이터를 어디서 얻는가"(acquisition: mock 키보드 조작 vs serial 실HW)와
"그 데이터를 어떤 프로토콜로 내보내는가"(transport: mqtt vs ros2)를 완전히
분리했다. settings.py의 ACQUISITION_MODE / UWB_TRANSPORT 두 값으로 각각 독립
선택 가능하다 (2x2 = 4가지 조합 모두 코드 변경 없이 지원됨).

실행 (game/ 디렉토리에서, assets/data/deploy 상대경로 때문에 core/가 아니라
game/ 기준으로 실행해야 함):
    python core/publisher_main.py
"""

import os
import sys
# core/ 안에서 형제 폴더인 acquisition/, transport/ 패키지(game/ 아래)를
# import하려면 game/ 디렉토리가 sys.path에 있어야 한다.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time

from settings import ACQUISITION_MODE, UWB_TRANSPORT, PUBLISH_HZ
from acquisition.distance_reader import create_distance_reader
from transport.distance_publisher import create_distance_publisher


def main():
    # settings.ACQUISITION_MODE("mock"/"serial"), settings.UWB_TRANSPORT("mqtt"/"ros2")
    # 값에 따라 구현체가 갈리지만, 이 함수는 두 인터페이스만 알면 된다.
    reader = create_distance_reader(ACQUISITION_MODE)
    publisher = create_distance_publisher(UWB_TRANSPORT)

    reader.start()
    publisher.start()
    print(f"[Publisher] acquisition={ACQUISITION_MODE}, transport={UWB_TRANSPORT}")

    publish_interval = 1.0 / PUBLISH_HZ

    try:
        while not reader.should_quit():
            distances = reader.read_distances()
            if distances:
                publisher.publish(distances)
            time.sleep(publish_interval)
    except KeyboardInterrupt:
        pass
    finally:
        reader.stop()
        publisher.stop()
        print("[Publisher] Stopped.")


if __name__ == "__main__":
    main()

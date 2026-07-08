# Screen Settings
WIDTH = 800
HEIGHT = 600

# Anchors Settings
ANCHORS = [(0, 0), (1.45, 0), (0, 0.79), (1.45, 0.79)] 

# Background Image
MENU_IMAGE = "assets/images/001.png"
INPUT_ID = "assets/images/006.png"
CAMERA_COVERED = "assets/images/002.png"
CAMERA_UNCOVERED = "assets/images/003.png"
FINAL_SCORE = "assets/images/004.png"
RANKING = "assets/images/005.png"

# Balloons Setting
RED_BALLOON = "assets/images/red_balloon.png"
BLUE_BALLOON = "assets/images/blue_balloon.png"
GREEN_BALLOON = "assets/images/green_balloon.png"
BLACK_BALLOON = "assets/images/black_balloon.png"
EXPLOSION = "assets/images/explosion.png"

BALLOON_IMAGES = [
    (RED_BALLOON, "red"),
    (BLUE_BALLOON, "blue"),
    (GREEN_BALLOON, "green"),
    (BLACK_BALLOON, "black"),
]

BALLOON_SCORES = {
    "black": 9,
    "red": 7,
    "blue": 5,
    "green": 3,
}

# Game Time Setting
TIME_LIMIT = 50

# --- Runtime data paths (폴더 재정리: data/ 아래로 통일) ---
DATA_DIR = "data"
RANKING_FILE = f"{DATA_DIR}/ranking.txt"

# --- 데이터 획득 방식 선택 (publisher_main.py가 사용) ---
# "mock"   : MockDistanceReader (키보드 조작 가상 태그, 하드웨어 불필요, 기본값)
# "serial" : SerialDistanceReader (실HW 시리얼 읽기, pyserial 필요)
# "어디서 데이터를 얻는가"(acquisition/)와 "어떤 프로토콜로 내보내는가"(transport/,
# 아래 UWB_TRANSPORT)는 서로 다른 축이라 각각 독립적으로 선택된다.
ACQUISITION_MODE = "mock"

# --- 전송 프로토콜 선택 (송신측 publisher_main.py / 수신측 uwb.py 양쪽 모두 적용) ---
# "mqtt" : MqttDistancePublisher + MqttDistanceSource (하드웨어 불필요, 기본값)
# "ros2" : Ros2DistancePublisher + Ros2DistanceSource (ROS2 환경 필요, 실HW 프로토콜과 동일)
UWB_TRANSPORT = "mqtt"

# --- MQTT 설정 (UWB_TRANSPORT="mqtt"일 때 송신측/수신측 공용) ---
# 실HW + ROS2 원본 버전은 refactoring 브랜치에 보존되어 있음
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC_DIST = "uwb/dist_data"
PUBLISH_HZ = 20  # publisher_main.py 발행 주기 (mqtt/ros2 공통)

# Mock virtual tag movement (keyboard-controlled), in meters, same frame as ANCHORS
TAG_START_POS = (0.7, 0.4)
TAG_MOVE_SPEED = 0.6       # meters / second
TAG_NOISE_STD = 0.02       # meters, gaussian noise added to simulated distances
TAG_HEIGHT = 0.15          # meters, fixed virtual tag height above anchor plane (z)
TAG_BOUND_MARGIN = 0.2     # meters, how far outside the anchor rectangle the tag may move

# --- Tracking accuracy metric (vision pointer를 기준값으로 사용) ---
# 주의(면접용 캐비닛): UWB 포인터와 비전 포인터는 화면에 그려질 때 서로 다른 변환을
# 거칩니다 (UWB는 '미터 좌표 * WIDTH' 스케일, 비전은 '카메라 이미지 내 정규화 좌표 * WIDTH').
# 즉 진짜 카메라-UWB 좌표계를 캘리브레이션한 값이 아니라, "화면 픽셀 상에서 두 포인터가
# 얼마나 겹쳐 보였는가"를 재는 근사 지표입니다. UWB 미터->픽셀 변환 스케일(WIDTH px/1m)을
# 그대로 역이용해 픽셀 거리를 cm로 환산합니다.
ACCURACY_RADIUS_CM = 5.0
PIXELS_PER_CM = WIDTH / 100.0   # uwb_x = uwb_meters * WIDTH 매핑에서 역산한 근사 스케일
TELEMETRY_DB_PATH = f"{DATA_DIR}/telemetry.db"

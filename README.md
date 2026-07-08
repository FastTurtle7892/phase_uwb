# 단일 채널을 활용한 1cm 이하 고정밀 UWB 구현 및 응용

> **UWB(초광대역) 통신의 단일 주파수 채널에서 위상 오차를 제거하여, 기존 DS-TWR 방식의 거리 측정 오차를 1cm 이하로 개선한 고정밀 실시간 측위 시스템(RTLS)**

[![Award](https://img.shields.io/badge/Award-전자파학회%20동상-orange)]()
[![UWB](https://img.shields.io/badge/UWB-DW3000-blue)](https://www.qvo.com/products/p/DW3000)
[![MCU](https://img.shields.io/badge/MCU-nRF52840-green)](https://www.nordicsemi.com/products/nrf52840)
[![Framework](https://img.shields.io/badge/Framework-ROS-lightgrey)](https://www.ros.org/)

---

## 1. 프로젝트 개요

- 표준 UWB(초광대역) DS-TWR(Double-Sided Two-Way Ranging) 기술은 송수신기 간 위상 오차로 인해 수 cm 수준의 거리 측정 오차를 보이며, 이는 고정밀 위치 추적이 필요한 AR, 스마트 홈 등의 응용 분야에서 한계점으로 작용합니다.

- 본 프로젝트는 이러한 한계를 극복하기 위해 **단일 주파수 채널** 환경에서 패킷 교환 시 발생하는 공통 위상 오차(Common Phase Offset)를 효과적으로 제거하는 알고리즘을 제안하고 구현했습니다.
- UWB 신호의 I/Q 데이터로부터 위상 정보를 복원하고 이를 거리 계산에 반영하여, 최종적으로 거리 측정 오차를 **1cm 이하**로 개선하는 데 성공했습니다.

- **논문**: "단일 채널을 활용한 1 cm 이하의 고정밀 UWB 구현 및 응용." *한국전자파학회논문지* 36.8 (2025): 749-756. (장윤석, 배윤수, 박효준, 정현우, 한수민, 장병준.)
  
---

## 2. 제안 방식 (Enhanced DS-TWR)

본 프로젝트는 다음과 같은 3단계 프로세스를 통해 고정밀 거리 측정을 구현합니다.

#### 1단계: 위상 복원 (Recovery Phase)
DS-TWR 통신 과정에서 수신된 I/Q 데이터를 기반으로 신호의 위상($\Phi$)을 복원합니다. 이 복원된 위상값은 두 장치 간의 정밀한 ToF(Time of Flight) 오차 정보를 포함하고 있습니다.

$$
\Phi_{rec}(t) = (\Phi_{Poll} + \Phi_{Resp}) - (\Phi_{Final} - \Phi_{Post fin}) = (-2\pi(2f_c)\tau_{los}) \mod 2\pi
$$

#### 2단계: 위상 정보를 이용한 거리 보정
기존 거리 측정값($D_{twr}$)과 복원된 위상($\Phi_{rec}$)을 결합하여 새로운 거리($D_{new}$)를 계산합니다. 이 과정에서 파장의 모호성(Ambiguity) 문제를 해결하기 위해 정수배 파장($N$)을 함께 추정하여 보정의 정확도를 높입니다.

$$
\lambda_{new} = \frac{c}{2f_c} \quad , \quad N = \text{round}(\frac{D_{twr}}{\lambda_{new}}) \quad , \quad D_{new} = (\frac{\Phi_{rec}}{2\pi} + N)\lambda_{new}
$$

> **[DS-TWR vs NEW DS-TWR 거리값 비교]**

 <div align="center" ><img width="70%" alt="image" src="https://github.com/user-attachments/assets/b6697ba5-b0b3-4c0e-ab38-031cb1340058" /></div>

#### 3단계: 필터링을 통한 좌표 안정화
보정된 거리값들을 활용하여 2D 좌표를 계산한 후, **Median 필터**와 **Kalman 필터**를 순차적으로 적용하여 최종 좌표의 노이즈와 지터를 제거하고 안정성을 확보합니다.

> **[기존 DS-TWR vs NEW DS-TWR 좌표 비교]**

 <div align="center">
  <img width="70%" alt="image" src="https://github.com/user-attachments/assets/13706900-f04a-47fc-a95b-577981941ae6" /> 
  </div>



---

## 3. 시스템 구성 및 데모

#### 하드웨어 구성
<div align="center">

<table align="center" width="90%">
  <tr>
    <th align="center">역할</th>
    <th align="center">칩셋 / 프레임워크</th>
    <th align="center">설명</th>
  </tr>
  <tr>
    <td align="center"><strong>Anchor / Tag</strong></td>
    <td align="center">Nordic nRF52840 (MCU)</td>
    <td align="center">메인 컨트롤러, 알고리즘 연산</td>
  </tr>
  <tr>
    <td align="center"><strong>Anchor / Tag</strong></td>
    <td align="center">Qorvo DW3000 (UWB)</td>
    <td align="center">DS-TWR 통신, I/Q 데이터 수집</td>
  </tr>
  <tr>
    <td align="center"><strong>중앙 처리 장치</strong></td>
    <td align="center">ROS (Framework)</td>
    <td align="center">다중 앵커 데이터 취합, 최종 좌표 계산 및 시각화</td>
  </tr>
</table>

</div>

#### 데이터 흐름
> 다중 Anchor(4개)는 Tag와의 거리를 각각 측정한 후, 이 거리 정보를 ROS 토픽을 통해 중앙 처리 장치로 전송합니다. 중앙 처리 장치는 수집된 거리값들을 기반으로 Tag의 최종 좌표를 실시간으로 계산하고 시각화합니다.


 <div align="center"><img width="70%"  alt="image" src="https://github.com/user-attachments/assets/f568a4da-809f-4c35-942a-1b0e504bc34e" /></div>


---

## 4. 결과 및 향후 연구

### ✅ 주요 성과
* **측정 정확도 1cm 이하 달성**: 기존 DS-TWR의 **오차 범위(수 cm)를 1cm 이하로 개선**하여 고정밀 측위의 가능성을 입증했습니다.
* **좌표 안정성 확보**: 필터링 알고리즘을 통해 최종 위치 좌표의 분산을 크게 줄여 RTLS의 신뢰성을 향상시켰습니다.
* **실시간 시스템 구현**: ROS 기반으로 다중 Anchor로부터 데이터를 실시간 수집 및 처리하는 시스템을 성공적으로 구축했습니다.

### ⚠️ 향후 연구 방향
* DS-TWR에서 교환되는 메시지 수를 줄이면서도 위상 복원 및 거리 보정을 효율적으로 수행할 수 있는 경량화된 통신 프로토콜을 연구하여 전력 효율성과 확장성을 높일 계획입니다.

---

## 5. 참고 문헌
* J. Ma, F. Zhang, B. Jin, C. Su, S. Li, Z. Wang, and J. Ni, “Push the limit of highly accurate ranging on commercial UWB devices,” in *Proceedings of the ACM on Interactive, Mobile, Wearable and Ubiquitous Technologies*, New York, NY, May 2024, pp. 1-27.

---

## 6. 데모 영상

<p align="center">
  <a href="https://www.youtube.com/watch?v=zzRW9kg5rdE">
    <img src="https://img.youtube.com/vi/zzRW9kg5rdE/0.jpg" width="600" alt="Demo Video Thumbnail">
  </a>
</p>

---

## 7. 수상
🏆 **한국 전자파 학회 제 5회 대학생 창의설계 경진대회 동상 수상**

---

## 8. [mqtt 브랜치] 하드웨어 없이 실행 가능한 MQTT 데모 모드

연구/논문은 실제 UWB 하드웨어(4x nRF52840+DW3000) + ROS2로 검증되었습니다(위 내용 전체).
하드웨어 반납 이후에도 `game/` 애플리케이션을 포터블하게 시연할 수 있도록, 이 브랜치에서는
센서 데이터 소스만 **실제 시리얼 → 키보드 조작 가상 태그 + MQTT** 로 교체했습니다.
트릴래터레이션 + 칼만 필터 등 하류 처리 로직은 원본과 동일합니다.

- **원본(ROS2 + 실하드웨어) 버전**: `refactoring` 브랜치
- **이 브랜치(mqtt)**: 하드웨어 없이 Windows/macOS/Linux 어디서든 실행 가능

### 실행 방법
반드시 `game/` 디렉토리에서 실행하세요 (assets/, data/, deploy/ 상대경로가 `game/` 기준이라
`core/`나 `transport/`, `acquisition/` 안에서 실행하면 안 됩니다).
```bash
cd game
pip install -r deploy/requirements.txt

# 1) 로컬 MQTT 브로커 실행 (mosquitto 설치 필요)
mosquitto -c deploy/mosquitto_mock.conf

# 2) 거리 데이터 발행 실행 (별도 터미널)
#    settings.ACQUISITION_MODE="mock"이면 화살표 키로 가상 태그 조작 창이 뜸
python core/publisher_main.py

# 3) 게임 실행 (별도 터미널)
python core/main.py
```

### 폴더 구조 (2026-07 재정리)
```
game/
├── core/              # 게임 로직 + 발행 진입점 (main, game, init, menu, ranking, objects,
│                        settings, camera, uwb, telemetry, publisher_main)
│                        - 서로 상대 import로 얽혀있어 이 폴더 안에서는 평평하게 유지
├── transport/         # DistanceSource/DistancePublisher 추상화 패키지 (전송 프로토콜: mqtt/ros2)
├── acquisition/       # DistanceReader 추상화 패키지 (데이터 획득 방식: mock/serial)
├── assets/            # 이미지 등 게임 리소스
├── deploy/            # requirements.txt, mosquitto_mock.conf
└── data/              # ranking.txt, telemetry.db (실행 중 생성/갱신되는 데이터)
```
(원본 uart2ros.py의 deprecation stub이 있던 `legacy/`는 정리 완료. 실HW 시리얼 로직은
`acquisition/serial_distance_reader.py`로, 원본 ROS2+하드웨어 전체 코드는 `refactoring`
브랜치로 이미 이전/보존되어 있어 더 이상 필요 없음.)
`core/main.py`와 `core/publisher_main.py`(둘 다 직접 실행되는 진입점) 맨 위에는
형제 폴더인 `transport/`, `acquisition/`를 import할 수 있도록 `game/`를 sys.path에
추가하는 코드가 들어있습니다. `core/` 안의 나머지 파일들끼리는 기존처럼
`from settings import ...` 같은 평범한 import로 서로를 찾습니다.

### 무엇이 바뀌었나
| 구분 | 원본(refactoring 브랜치) | 이 브랜치(mqtt) |
|---|---|---|
| 센서 데이터 소스 | 실제 UWB 앵커 4대 (USB 시리얼) | 키보드 조작 가상 태그 (`acquisition/mock_distance_reader.py`) |
| 데이터 전달 | ROS2 topic (`dist_data`) | MQTT topic (`uwb/dist_data`) |
| 수신측 처리 | `rclpy.Node` 서브스크라이버 | `paho-mqtt` 클라이언트 (백그라운드 스레드) |
| 트릴래터레이션/칼만필터 | 동일 | 동일 (로직 변경 없음) |
| 실행 환경 | Ubuntu + ROS2 필수 | OS 무관, ROS2 불필요 |

### 8-1. DistanceSource 추상화 (RobotPal의 NetworkTransport 패턴 재사용)

ROS2→MQTT 전환을 `uwb.py`를 직접 뜯어고치는 대신, **인터페이스로 추상화**했습니다
(RobotPal의 `NetworkTransport` 인터페이스 + `TcpNetworkTransport`/`WebSocketTransport`
구현체 + `Create()` 팩토리와 동일한 구조 — 의존성 역전 원칙(DIP) / Strategy 패턴).

```
DistanceSource (interface)              ← distance_source.py
    + start()
    + set_on_distances(callback)
    + stop()

MqttDistanceSource(DistanceSource)       ← mqtt_distance_source.py  (모의데이터, 기본값)
Ros2DistanceSource(DistanceSource)       ← ros2_distance_source.py (실하드웨어, ROS2 필요)

Distance2Coord                           ← uwb.py: source가 뭔지 모르고 인터페이스만 사용
    def __init__(self, source: DistanceSource):
        self.source = source
        self.source.set_on_distances(self._on_distances)
        self.source.start()
```

덕분에 `settings.py`의 `UWB_TRANSPORT` 값(`"mqtt"` 또는 `"ros2"`)만 바꾸면 브랜치를
나눌 필요 없이 같은 코드베이스에서 실하드웨어/모의데이터 둘 다 지원합니다.
`ros2_distance_source.py`는 `kind="ros2"`를 선택했을 때만 import되므로, 기본값인
`"mqtt"`로 쓰는 한 ROS2가 설치되어 있지 않아도 전혀 문제없습니다.

**송신측(core/publisher_main.py)도 동일한 패턴으로 대칭 추상화되어 있습니다.**
`distance_publisher.py`(인터페이스) + `mqtt_distance_publisher.py` / `ros2_distance_publisher.py`
(구현체). "거리 데이터가 어디서 오는가"(`acquisition/`: 키보드 조작 모의데이터 vs
실HW 시리얼 읽기)와 "어떤 프로토콜로 내보내는가"(`transport/`: MQTT vs ROS2)는
서로 완전히 다른 축의 관심사로 분리했고, 각각 `settings.py`의
`ACQUISITION_MODE`("mock"/"serial")와 `UWB_TRANSPORT`("mqtt"/"ros2") 값으로
독립적으로 선택됩니다 (2x2 = 4가지 조합 모두 코드 변경 없이 지원).

```
DistanceReader (interface)               ←──────────────┐  acquisition/distance_reader.py
    MockDistanceReader                                    │ ACQUISITION_MODE 값으로 선택
    SerialDistanceReader                                   │ (원본 uart2ros.py의 시리얼
        │  (거리 데이터 생성, 프로토콜 무관)                  │  읽기 로직을 그대로 복원)
        ▼                                                  │
core/publisher_main.py (진입점: reader → publisher 연결) ──┘
        │
        ▼
DistancePublisher (interface)         ←──────────────┐
    MqttDistancePublisher                             │ 같은 UWB_TRANSPORT 값으로
    Ros2DistancePublisher                              │ 송/수신이 함께 전환됨
        │  (MQTT topic 또는 ROS2 topic 'dist_data')     │
        ▼                                              │
DistanceSource (interface)  ──────────────────────────┘
    MqttDistanceSource / Ros2DistanceSource
        │
        ▼
Distance2Coord (트릴래터레이션 + 칼만필터, 프로토콜 무관)
```

**acquisition/의 두 구현체:**
- `MockDistanceReader` — 화살표 키로 조작하는 가상 태그 위치를 기준으로 거리 4개를
  노이즈 포함해서 순방향 계산한다 (트릴래터레이션의 반대 방향). 가상 태그의 실제
  (x, y)는 여기서만 알고 있고 절대 전송하지 않는다 — 원본 하드웨어가 거리 4개만
  보내던 프로토콜을 그대로 지킨다.
- `SerialDistanceReader` — 원본 `uart2ros.py`(`SerialDataPublisher.read_from_port`)가
  4개의 USB 시리얼 포트에서 `"라벨|거리"` 형식을 파싱하던 로직을 그대로 복원했다.
  ROS2 발행 부분만 `transport/ros2_distance_publisher.py`로 분리했을 뿐 파싱 로직은
  동일하다. 하드웨어가 없어 현재는 실행 검증이 불가능하지만, 코드 자체는 원본과 같다.

"""
MockDistanceReader — DistanceReader의 모의(mock) 구현체.

하드웨어 없이, 화살표 키로 조작하는 가상 UWB 태그 위치를 기준으로 4개 앵커까지의
거리를 노이즈 포함해서 역산한다 (트릴래터레이션의 반대 방향 - 순방향 계산).
가상 태그의 실제 (x, y)는 여기서만 알고 있을 뿐, 절대 밖으로 내보내지 않는다 -
원본 하드웨어가 거리 4개만 보내던 것과 동일한 프로토콜을 지킨다.

이전 mock_uwb_publisher.py에 있던 로직(화살표 키 처리, 거리 계산, 디버그 창
그리기)을 그대로 옮겨왔다. 발행(publish)은 더 이상 이 클래스의 책임이 아니다 -
publisher_main.py가 이 클래스의 read_distances() 결과를 받아
transport.create_distance_publisher()로 내보낸다.
"""

import math
import random
import time
from typing import List, Optional

import pygame

from acquisition.distance_reader import DistanceReader
from settings import (
    ANCHORS, TAG_START_POS, TAG_MOVE_SPEED, TAG_NOISE_STD, TAG_HEIGHT, TAG_BOUND_MARGIN,
)

WINDOW_W, WINDOW_H = 480, 360


class MockDistanceReader(DistanceReader):
    def __init__(self):
        self._screen = None
        self._font = None
        self._last_time = None
        self._tag_x, self._tag_y = TAG_START_POS
        self._bounds = self._anchor_bounds()
        self._quit = False

    @staticmethod
    def _anchor_bounds():
        xs = [a[0] for a in ANCHORS]
        ys = [a[1] for a in ANCHORS]
        return (min(xs) - TAG_BOUND_MARGIN, max(xs) + TAG_BOUND_MARGIN,
                min(ys) - TAG_BOUND_MARGIN, max(ys) + TAG_BOUND_MARGIN)

    def start(self) -> None:
        pygame.init()
        self._screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        pygame.display.set_caption("Mock UWB Tag Controller (Demo)")
        self._font = pygame.font.SysFont("arial", 16)
        self._last_time = time.time()

    def should_quit(self) -> bool:
        return self._quit

    def read_distances(self) -> Optional[List[float]]:
        # 발행 주기(PUBLISH_HZ)는 호출자(publisher_main.py)가 조절하므로,
        # 여기서는 별도의 프레임 제한(clock.tick) 없이 호출될 때마다 한 스텝 진행한다.
        now = time.time()
        dt = now - self._last_time
        self._last_time = now

        min_x, max_x, min_y, max_y = self._bounds

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit = True
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self._quit = True

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self._tag_x -= TAG_MOVE_SPEED * dt
        if keys[pygame.K_RIGHT]:
            self._tag_x += TAG_MOVE_SPEED * dt
        if keys[pygame.K_UP]:
            self._tag_y += TAG_MOVE_SPEED * dt
        if keys[pygame.K_DOWN]:
            self._tag_y -= TAG_MOVE_SPEED * dt

        self._tag_x = max(min_x, min(max_x, self._tag_x))
        self._tag_y = max(min_y, min(max_y, self._tag_y))

        distances = []
        for ax, ay in ANCHORS:
            d = math.sqrt((self._tag_x - ax) ** 2 + (self._tag_y - ay) ** 2 + TAG_HEIGHT ** 2)
            d += random.gauss(0, TAG_NOISE_STD)
            distances.append(max(0.01, d))

        self._draw(min_x, max_x, min_y, max_y)
        return distances

    def _to_screen(self, x, y, min_x, max_x, min_y, max_y):
        sx = int((x - min_x) / (max_x - min_x) * WINDOW_W)
        sy = int(WINDOW_H - (y - min_y) / (max_y - min_y) * WINDOW_H)
        return sx, sy

    def _draw(self, min_x, max_x, min_y, max_y):
        self._screen.fill((20, 20, 20))
        for ax, ay in ANCHORS:
            sx, sy = self._to_screen(ax, ay, min_x, max_x, min_y, max_y)
            pygame.draw.rect(self._screen, (80, 160, 255), (sx - 6, sy - 6, 12, 12))

        tsx, tsy = self._to_screen(self._tag_x, self._tag_y, min_x, max_x, min_y, max_y)
        pygame.draw.circle(self._screen, (255, 200, 0), (tsx, tsy), 8)

        info_lines = [
            "Arrow keys: move virtual UWB tag   |   ESC: quit",
            f"Tag pos (m): x={self._tag_x:.2f}, y={self._tag_y:.2f}",
        ]
        for i, line in enumerate(info_lines):
            text = self._font.render(line, True, (230, 230, 230))
            self._screen.blit(text, (10, WINDOW_H - 50 + i * 20))

        pygame.display.flip()

    def stop(self) -> None:
        pygame.quit()

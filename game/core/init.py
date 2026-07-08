import pygame
from objects import Balloon, CameraPointer, UWBPointer
from settings import BALLOON_IMAGES, WIDTH, HEIGHT, UWB_TRANSPORT
from uwb import Distance2Coord
from transport.distance_source import create_distance_source
from camera import Camera
from telemetry import TelemetryLogger

# Initialize Game : Init pygame, camera, balloons, uwb(DistanceSource: mqtt or ros2) ......
def initialize_game():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
    #screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("풍선 터뜨리기")

    # settings.UWB_TRANSPORT 값("mqtt" 기본 / "ros2")에 따라 구현체가 갈립니다.
    # Distance2Coord는 어떤 구현체인지 몰라도 동일하게 동작합니다 (DistanceSource 인터페이스).
    source = create_distance_source(UWB_TRANSPORT)
    node = Distance2Coord(source)
    camera = Camera()
    balloons = initialize_balloons() 
    camera_pointer = CameraPointer()
    uwb_pointer = UWBPointer()
    telemetry = TelemetryLogger()

    return screen, node, camera, balloons, camera_pointer, uwb_pointer, telemetry

# Initialize Balloons : Generate 4 big balloons
def initialize_balloons():
    initial_balloons = [
        Balloon(image_path, color, size=(150, 210))  
        for image_path, color in BALLOON_IMAGES
    ]
    return initial_balloons

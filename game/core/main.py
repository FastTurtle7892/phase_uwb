import os
import sys
# core/ 안에서 형제 폴더인 transport/ 패키지(game/transport/)를 import하려면
# game/ 디렉토리가 sys.path에 있어야 한다. core/*.py 파일들끼리(settings, init 등)는
# 스크립트 실행 시 자동으로 추가되는 core/ 자체 경로로 해결되므로 문제 없음.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
from settings import *
from init import *
from menu import *
from game import *
from ranking import *
from controller import handle_events
from objects import Balloon, CameraPointer, UWBPointer
from camera import Camera
from uwb import Distance2Coord
import random
import time

# Run whole process based on state
# State : menu, play, score, ranking
def main():
    try:
        screen, node, camera, balloons, camera_pointer, uwb_pointer, telemetry = initialize_game()
        game_state = "menu"
        accuracy_pct = None

        while game_state != "quit":
            if game_state == "menu":
                menu_result = main_menu(screen)
                if menu_result == "start":
                    user_id = get_user_id(screen)
                    if not user_id:
                        break
                    game_state = "play"
                elif menu_result == "ranking":
                    game_state = "ranking"
            elif game_state == "play":
                telemetry.start_session(user_id)
                score, accuracy_pct = game_loop(screen, node, camera, balloons, camera_pointer, uwb_pointer, telemetry)
                balloons = initialize_balloons()
                if(score != "menu"):
                    telemetry.end_session(score, accuracy_pct)
                    save_to_ranking(user_id, score)
                    game_state = "score"
                else:
                    game_state = score
            elif game_state == "score":
                final_result = show_final_screen(screen, score, accuracy_pct)
                if final_result == "menu":
                    game_state = "menu"
                elif final_result == "retry":
                    balloons = initialize_balloons()
                    game_state = "play"
                elif final_result == "ranking":
                    game_state = "ranking"
            elif game_state == "ranking":
                ranking_result = show_ranking_screen(screen)
                game_state = ranking_result  

    except KeyboardInterrupt:
        print("게임이 종료되었습니다.")
    finally:
        camera.release()
        node.disconnect()  # MQTT client loop_stop + disconnect (rclpy.shutdown() 대체)
        telemetry.close()
        pygame.quit()


if __name__ == "__main__":
    main()


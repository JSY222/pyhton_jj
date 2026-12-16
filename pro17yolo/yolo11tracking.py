# Yolo Tracking이란?
# object Detection(이미지) vs object Tracking(영상)
# 이번에는 object Tracking이다!!

# Object Detection : 객체의 종류 및 위치 탐지
# Object Tracking : 동일한 객체의 ID 및 이동 추적 -> 1초에 몇 장의 이미지를 보여주는가?(FPS) - 일반적으로 24FPS / 30FPS / 60FPS를 사용한다.
# 1초에 30장의 정지된 화면을 보여줌 = 30FPS

# 그때 1초에 들어가는 사진 30장에 대해서 각 이미지에 대해서 번호표를 달아줌
# 30장의 이미지를 별도로 본다. 
# 1번째 사진에 자동차가 나타나면 해당 사진에서 해당 위치에 id를 매긴다.
# 다음 번째 사진도 동일한 차량이 나타나면 동일한 id를 부여하여 id를 매긴다.
# 이렇게 30장의 모든 자동차에 id를 매겨 영상에서도 객체를 추적할 수 있다. = 이전 프레임과 현재 프레임의 객체가 동일한 객체인지 판단한다.

# Yolo Tracking에 쓰이는 주요 알고리즘
# 1. SORT
# 2. DEEP sorted
# 3. Byte Track => 우린 이걸 이용한다
# 4. BoT-sorted
# 5. OC-sort
# 6. Ultralytic Sort

import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

import cv2
from ultralytics import YOLO

model = YOLO('yolov8n.pt')
video_path = 'road_Car.mp4'
cap = cv2.VideoCapture(video_path) # 영상에 대한 경로 정의

# 해당 영상의 몇 FPS인지 확인
fps = cap.get(cv2.CAP_PROP_FPS)
frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

print(f"영상 FPS: {fps:.2f}")
print(f"전체 프레임 수: {frame_count}장")

if fps > 0:
    print(f"영상 길이: {frame_count / fps:.2f}초")

if not cap.isOpened():
    print('동영상 확인 불가')
    exit
# ----------------------------

while True:
    ret, frame = cap.read()
    if not ret:
        break

    result = model.track( # yolo모델에서 frame단위로 객체 탐지를 함
        source = frame, # FPS에 대해서 1장의 이미지(1Frame)를 불러옴 = 1장의 이미지(30장 중(영상))를 기억 해둠
        persist = True, # 이전 이미지의 추적 정보를 기억하고 있겠다. = 여러 Frame에서 추적 정보를 유지하겠다는 뜻이다. 
        tracker = 'bytetrack.yaml',  # bytetrack.yaml이란 객체 추적에 사용할 알고리즘 중 하나이다.
        verbose = False # 로그 출력(Yolo의 처리 상황)은 하지 않는다. 탐지·추적 기능은 그대로 실행되고, 터미널에 표시되는 메시지만 줄어든다.
    )

    result = result[0] # yolo tracking 결과(list)에서 첫번째 결과를 기억한다.

    # 박스 정보(Image Detection)와 추적 ID가 있는 경우
    if result.boxes is not None and result.boxes.id is not None:
        boxes = result.boxes.xyxy.cpu().numpy() # 이미지의 해당 객체의 좌표를 탐지할 Bounding Box의 위치를 numpy타입으로 받음
        ids = result.boxes.id.cpu().numpy().astype(int) 
        # 이제 box 정보와 id까지 알았다.

        # 탐지된 객체들의 클래스 번호 얻기
        class_id = result.boxes.cls.cpu().numpy().astype(int) # 탐지된 객체들의 class번호를 얻는다. 

        # 박스좌표(boxes), 추적ID(ids), 클래스 번호(class_id)를 하나로 묶어서 반복 처리
        for box, track_id, class_id in zip(boxes, ids, class_id):
            x1, y1, x2, y2 = map(int, box) # 실수 좌표로 정수로 변환
            class_name = result.names[class_id] # ex) 0 -> 'person'
            print(f"ID:{track_id}, class:{class_name}, box좌표:{x1}{y1}{x2}{y2}")

        # Yolo가 탐지한 결과 이미지 출력
        annotated_frame = result.plot()

        display_frame = cv2.resize(annotated_frame, (960, 540))
        cv2.imshow('YOLO Tracking', display_frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

cap.release() # 자원 해제
cv2.destroyAllWindows() # opencv로 생성한 모든 창을 닫아라

# ID:1, class:car, box좌표:20407372116795
# ID:23, class:car, box좌표:21978342310926
# ID:44, class:car, box좌표:13318991451983
# ID:1, class:car, box좌표:20377352115796
# ID:23, class:car, box좌표:21948332304924
# ID:44, class:car, box좌표:13309031449985 
# 반복문의 결과가 이렇게 나오는데 
# 정리하면 지금 21초 짜리 영상에서 각 1초마다 25frame이미지가 있다면 총 525장의 이미지(frame)에 대해서 
# yolo모델이 객체(차량)를 탐지하고 1, 23, 44 ... 이라는 id를 bounding box로 탐지하여 id를 매긴것이다.


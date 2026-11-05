from ultralytics import YOLO
from picamera2 import Picamera2
import cv2
import numpy as np
import collections
import time
import serial
import os

# 설정값
MODEL_PATH = "/home/dogodog0401/best.pt"
FRAME_WIDTH = 640
FRAME_HEIGHT = 480

HIGH_CONF = 70
LOW_CONF = 50
BRIGHTNESS_THRESHOLD = 155
STD_THRESHOLD = 15.5

RESULT_WAIT_TIME = 3
GAUGE_MAX = 100
GAUGE_STEP = 3


# 아두이노 연결
try:
    ser = serial.Serial('/dev/ttyACM0', 9600, timeout=1)
except serial.SerialException:
    try:
        ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)
    except serial.SerialException:
        ser = None


# YOLO 및 카메라 설정
model = YOLO(MODEL_PATH)

picam2 = Picamera2()
config = picam2.create_preview_configuration(
    main={"size": (FRAME_WIDTH, FRAME_HEIGHT)}
)
picam2.configure(config)
picam2.start()

# 전체화면
cv2.namedWindow("Sorting System", cv2.WINDOW_NORMAL)
cv2.setWindowProperty(
    "Sorting System",
    cv2.WND_PROP_FULLSCREEN,
    cv2.WINDOW_FULLSCREEN
)


# 상태 변수
history_b, history_std = [
    collections.deque(maxlen=15) for _ in range(2)
]

gauge_count = 0
final_decision = "Scanning..."
final_stats = {"b": 0, "std": 0, "conf": 0}
is_waiting = False
wait_start_time = 0


while True:
    # 카메라 및 YOLO 검출
    frame = picam2.capture_array()
    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    results = model(frame, imgsz=320, conf=0.5, iou=0.45, verbose=False)

    detected = False

    if results and len(results[0].boxes) > 0:
        detected = True

        for box in results[0].boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            yolo_label = model.names[int(box.cls[0])]
            conf_score = box.conf[0].item() * 100

            # ROI 계산
            cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
            bw, bh = x2 - x1, y2 - y1
            rw, rh = int(bw * 0.5 // 2), int(bh * 0.5 // 2)

            rx1, ry1 = max(0, cx - rw), max(0, cy - rh)
            rx2 = min(FRAME_WIDTH, cx + rw)
            ry2 = min(FRAME_HEIGHT, cy + rh)

            # 검출 영역 표시
            cv2.putText(
                frame,
                f"{yolo_label} {conf_score:.1f}%",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 0, 255),
                2
            )

            cv2.rectangle(frame, (rx1, ry1), (rx2, ry2), (255, 255, 255), 2)
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)

            roi = frame[ry1:ry2, rx1:rx2].copy()

            if roi.size > 0:
                # 밝기 및 표준편차 계산
                hsv_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
                v_chan = hsv_roi[:, :, 2]
                v_mask = v_chan < 220

                curr_v = (
                    np.mean(v_chan[v_mask])
                    if np.any(v_mask)
                    else np.mean(v_chan)
                )

                gray_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
                curr_std = np.std(gray_roi)

                history_b.append(curr_v)
                history_std.append(curr_std)

                avg_b = sum(history_b) / len(history_b)
                avg_std = sum(history_std) / len(history_std)

                # 게이지
                if not is_waiting:
                    gauge_count += GAUGE_STEP

                    if gauge_count > GAUGE_MAX:
                        gauge_count = GAUGE_MAX

                cv2.rectangle(frame, (50, 50), (300, 80), (255, 255, 255), 2)
                cv2.rectangle(
                    frame,
                    (50, 50),
                    (50 + int(gauge_count * 2.5), 80),
                    (0, 255, 0),
                    -1
                )

                # 측정값 표시
                info_texts = [
                    f"YOLO: {yolo_label} ({conf_score:.1f}%)",
                    f"B: {avg_b:.1f}",
                    f"Std: {avg_std:.1f}"
                ]

                for i, txt in enumerate(reversed(info_texts)):
                    cv2.putText(
                        frame,
                        txt,
                        (10, 470 - (i * 25)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        2
                    )

                # 최종 분류
                if gauge_count >= GAUGE_MAX and not is_waiting:
                    if conf_score >= HIGH_CONF:
                        final_decision = yolo_label.upper()

                    else:
                        if avg_b <= BRIGHTNESS_THRESHOLD:
                            final_decision = "PET"

                        else:
                            if (
                                yolo_label.upper() in ["PP", "PS"]
                                and conf_score >= LOW_CONF
                            ):
                                if avg_std <= STD_THRESHOLD:
                                    final_decision = "PS"
                                else:
                                    final_decision = "PP"

                            elif (
                                yolo_label.upper() == "PE"
                                and conf_score >= LOW_CONF
                            ):
                                final_decision = "PE"

                            else:
                                final_decision = "Unknown"

                    final_stats["b"] = avg_b
                    final_stats["std"] = avg_std
                    final_stats["conf"] = conf_score

                    # 아두이노 전송
                    if final_decision != "Unknown" and ser:
                        mapping = {
                            "PET": b'T',
                            "PE": b'E',
                            "PP": b'P',
                            "PS": b'S'
                        }

                        if final_decision in mapping:
                            ser.write(mapping[final_decision])

                    is_waiting = True
                    wait_start_time = time.time()


    # 미검출 시 초기화
    if not detected and not is_waiting:
        gauge_count = 0
        final_decision = "Scanning..."


    # 결과 표시
    if is_waiting:
        text_result = f"RESULT: {final_decision}"
        text_size = cv2.getTextSize(
            text_result,
            cv2.FONT_HERSHEY_SIMPLEX,
            1.5,
            4
        )[0]

        text_x = (frame.shape[1] - text_size[0]) // 2

        cv2.putText(
            frame,
            text_result,
            (text_x, 200),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.5,
            (0, 255, 0),
            4
        )

        stat_text = (
            f"CONF:{final_stats['conf']:.1f}%  "
            f"B:{final_stats['b']:.1f}  "
            f"Std:{final_stats['std']:.1f}"
        )

        stat_size = cv2.getTextSize(
            stat_text,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            2
        )[0]

        stat_x = (frame.shape[1] - stat_size[0]) // 2

        cv2.putText(
            frame,
            stat_text,
            (stat_x, 260),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        # 3초 후 초기화
        if time.time() - wait_start_time > RESULT_WAIT_TIME:
            is_waiting = False
            gauge_count = 0
            history_b.clear()
            history_std.clear()


    cv2.imshow("Sorting System", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break


cv2.destroyAllWindows()
picam2.stop()
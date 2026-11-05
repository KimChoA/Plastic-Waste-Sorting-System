<div align="center">

# ♻️ Plastic Waste Sorting System

### Raspberry Pi 5 · YOLOv8 · Arduino 기반 실시간 플라스틱 폐기물 분류 시스템

![Python](https://img.shields.io/badge/Language-Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Arduino](https://img.shields.io/badge/Controller-Arduino%20UNO-00979D?style=flat-square&logo=arduino&logoColor=white)
![YOLOv8](https://img.shields.io/badge/Detection-YOLOv8-111827?style=flat-square)
![OpenCV](https://img.shields.io/badge/Vision-OpenCV-5C3EE8?style=flat-square&logo=opencv&logoColor=white)
![Raspberry Pi](https://img.shields.io/badge/Hardware-Raspberry%20Pi%205-A22846?style=flat-square&logo=raspberrypi&logoColor=white)
![Serial](https://img.shields.io/badge/Communication-USB%20Serial-orange?style=flat-square)
![Team Project](https://img.shields.io/badge/Project-Team%20Project-f43f5e?style=flat-square)

**카메라 영상에서 PET · PE · PP · PS를 인식하고,**  
**영상 특징 기반 보조 판단과 서보모터 제어를 통해 재질별 수거함으로 자동 분류하는 시스템입니다.**

[▶ 시연 영상](https://youtu.be/e9JKECBJB9w)

</div>

---

## 📌 프로젝트 개요

**Plastic Waste Sorting System**은 Raspberry Pi 5에서 YOLOv8으로 플라스틱을 탐지하고, 분류 결과를 Arduino UNO에 전달하여 실제 분류 장치를 동작시키는 임베디드 시스템입니다.

YOLOv8의 예측 신뢰도가 낮을 때는 객체 영역의 **명도와 표준편차를 이용하는 HPCA(Hybrid Plastic Classification Algorithm)**를 적용하여 분류 결과를 보완합니다.

영상 인식부터 재질 판단, USB 직렬 통신, 서보모터 구동까지 연결하여 **플라스틱 투입 → 재질 인식 → 분류 경로 설정 → 수거함 분류**로 이어지는 자동화 과정을 구현했습니다.

| 항목 | 내용 |
|---|---|
| 프로젝트명 | 라즈베리파이 5와 YOLOv8에 기반한 실시간 플라스틱 폐기물 분류시스템 |
| 개발 기간 | 2026.03.02 ~ 2026.06.02 |
| 개발 인원 | 4명 |
| 분류 대상 | PET, PE, PP, PS |
| 핵심 기술 | YOLOv8 객체 탐지, ROI 영상 분석, HPCA, USB 직렬 통신, 서보모터 제어 |

---

## 🎯 프로젝트 목표

- 카메라 영상에서 네 가지 플라스틱 재질을 실시간으로 탐지하고 분류
- YOLOv8 단독 예측으로 구분하기 어려운 재질을 영상 특징 기반 판단으로 보완
- Raspberry Pi 5와 Arduino UNO의 역할을 나누어 영상 처리와 기구 제어를 연동
- 분류 결과에 따라 서보모터를 구동하여 각 재질에 해당하는 수거함으로 자동 배출
- 조명과 객체 위치에 따른 인식 성능 차이를 실험하고 적합한 촬영 조건 도출

---

## 💡 프로젝트 배경

플라스틱은 재질별 특성이 달라 재활용 과정에서 구분이 필요하지만, 외형이 비슷한 제품은 육안이나 영상만으로 구분하기 어렵습니다.

본 프로젝트에서는 **딥러닝 기반 객체 탐지와 영상 특징 분석을 결합**하고, 판단 결과를 물리적인 분류 장치에 연결하여 소형 자동 분류 시스템을 구현하고자 했습니다.

특히 PP와 PS처럼 외형이 유사한 재질의 오분류를 줄이기 위해, 실험 환경에서 측정한 명도와 표준편차를 보조 판단 기준으로 사용했습니다.

---

## 🧰 개발 환경 / 기술 스택

| 구분 | 사용 기술 및 장치 |
|---|---|
| Language | Python, Arduino C/C++ |
| Object Detection | Ultralytics YOLOv8 |
| Image Processing | OpenCV, NumPy |
| Camera Interface | Picamera2 |
| Communication | USB Serial, pySerial, 9600 bps |
| Main Controller | Raspberry Pi 5 |
| Motor Controller | Arduino UNO |
| Camera | Raspberry Pi 카메라 모듈 |
| Actuator | 서보모터 4개, SG90 / MG90S |
| Lighting | 고휘도 백색 LED 모듈 |
| Model Training | Google Colab, NVIDIA Tesla T4 GPU |

---

## 👥 팀 구성

| 팀원 | 담당 영역 | 주요 구현 내용 |
|---|---|---|
| 이해준 |  |  |
| 김초아 |  |  |
| 조영준 |  |  |
| 김승환 |  |  |

---

## ✨ 주요 기능

### 📷 1. 실시간 영상 수집 및 객체 탐지

- Picamera2를 이용해 640 × 480 해상도의 카메라 영상 수집
- 학습된 YOLOv8 모델로 PET, PE, PP, PS 탐지
- 객체의 검출 영역, 예측 클래스, 신뢰도를 화면에 표시
- 현재 실행 코드에서 YOLO 추론 설정은 `imgsz=320`, `conf=0.5`, `iou=0.45` 사용

### 🔍 2. ROI 기반 영상 특징 분석

- 검출된 객체의 중앙에서 가로·세로 각각 약 50%에 해당하는 ROI 추출
- HSV 영상의 V 채널을 이용하여 명도 계산
- 명도 계산 시 V 값이 220 미만인 픽셀을 우선 사용하여 강한 반사광의 영향 완화
- 회색조 영상의 픽셀 표준편차를 계산하여 밝기 분포의 변화를 수치화
- 최근 최대 15개 측정값의 평균을 최종 판단에 사용

### 🧠 3. HPCA 기반 보조 분류

- YOLO 신뢰도가 70% 이상이면 모델 예측 결과 채택
- 70% 미만이면 명도와 표준편차를 활용해 결과 보완
- 낮은 명도는 PET의 보조 판별 기준으로 사용
- PP·PS 예측 결과는 표준편차를 기준으로 구분
- PE는 명도·표준편차의 분포가 넓어, 밝기 조건 확인 후 YOLO 예측을 유지

### 🔌 4. Raspberry Pi–Arduino 통신

- USB 직렬 통신으로 최종 분류 결과를 한 글자 명령으로 전송
- `/dev/ttyACM0` 연결을 먼저 시도하고 실패하면 `/dev/ttyUSB0` 시도
- Arduino는 수신한 명령에 대응하는 모터 동작 실행
- 동작 후 남아 있는 수신 데이터를 비워 연속 명령으로 인한 중복 동작 완화

### ⚙️ 5. 서보모터 기반 자동 분류

- 서보모터 4개를 이용해 플라스틱의 배출 경로 제어
- 재질별로 가이드 위치를 설정한 뒤 투입부 동작 수행
- 동작 사이에 대기 시간을 두어 플라스틱 이동과 기구 동작 시간 확보
- 분류 후 초기 각도로 복귀하여 다음 분류 준비

### 🖥️ 6. 실시간 상태 표시

- 전체화면으로 실시간 영상 출력
- 분류 진행 게이지 표시
- YOLO 예측값, 신뢰도, 명도, 표준편차 출력
- 최종 분류 결과와 판단에 사용한 수치를 3초간 표시
- `q` 키로 프로그램 종료

---

## 🧠 HPCA 판단 기준

다음 표는 저장소에 포함된 **현재 Python 코드의 실행 조건**입니다. 아래 조건은 위에서부터 순서대로 적용됩니다.

| 순서 | 조건 | 최종 결과 |
|---|---|---|
| 1 | YOLO 신뢰도 ≥ 70% | YOLO 예측 클래스 |
| 2 | YOLO 신뢰도 < 70%, 평균 명도 ≤ 155 | PET |
| 3 | 평균 명도 > 155, YOLO 예측이 PP 또는 PS, 신뢰도 50% 이상 70% 미만, 평균 표준편차 ≤ 15.5 | PS |
| 4 | 위 PP·PS 조건에서 평균 표준편차 > 15.5 | PP |
| 5 | 평균 명도 > 155, YOLO 예측이 PE, 신뢰도 50% 이상 70% 미만 | PE |
| 6 | 나머지 조건 | Unknown |

> 논문에서는 표준편차 **15.5 이상을 PP**로 설명하지만, 현재 코드는 **15.5 이하를 PS, 초과를 PP**로 처리합니다. 정확히 15.5인 경우에 차이가 있으며, 이 README의 실행 로직은 코드 기준으로 작성했습니다.
>
> 명도·표준편차 임계값은 본 프로젝트의 촬영 환경과 샘플을 바탕으로 도출한 값입니다.

---

## 🔄 시스템 흐름도

```mermaid
flowchart TD
    A["카메라 영상 수집"] --> B["YOLOv8 객체 탐지"]
    B --> C{"객체 검출?"}
    C -->|아니요| A
    C -->|예| D["ROI 명도·표준편차 계산 및 누적"]
    D --> E{"게이지 완료?"}
    E -->|아니요| A
    E -->|예| F{"신뢰도 70% 이상?"}
    F -->|예| G["YOLO 예측 채택"]
    F -->|아니요| H["HPCA 보조 판단"]
    G --> I{"전송 가능한 분류 결과?"}
    H --> I
    I -->|예| J["Arduino로 재질 명령 전송"]
    J --> K["서보모터 구동 및 수거함 분류"]
    I -->|아니요| L["결과 표시 및 3초 대기"]
    K --> L
    L --> M["측정 이력·게이지 초기화"]
    M --> A
```

---

## 📡 통신 명령

Raspberry Pi에서 최종 재질을 결정하면 다음 명령을 Arduino로 전송합니다.

| 재질 | 전송 문자 | Arduino 동작 |
|---|---|---|
| PET | `T` | PET 경로로 분류 |
| PE | `E` | PE 경로로 분류 |
| PP | `P` | PP 경로로 분류 |
| PS | `S` | PS 경로로 분류 |
| Unknown | 전송하지 않음 | 분류 명령 실행하지 않음 |

통신 속도는 양쪽 모두 **9600 bps**로 설정되어 있습니다.

---

## ⚙️ 서보모터 연결

| 코드 내 객체 | Arduino 핀 | 초기 각도 |
|---|---|---|
| `upservo` | D9 | 93° |
| `hservo` | D6 | 90° |
| `lservo` | D5 | 86° |
| `rservo` | D3 | 102° |

모터 각도와 대기 시간은 제작한 기구의 이동 범위에 맞춰 설정한 값입니다. 다른 기구에 적용할 때는 해당 장치에 맞게 조정해야 합니다.

---

## 📊 데이터셋 및 실험 결과

### 데이터셋 구성

논문에 기재된 학습 환경은 다음과 같습니다.

| 항목 | 내용 |
|---|---|
| 클래스 | PET, PE, PP, PS |
| 전체 이미지 수 | 5,257장 |
| 클래스별 이미지 수 | 각 900장 이상 |
| 학습 / 검증 비율 | 80% / 20% |
| 학습 환경 | Google Colab, NVIDIA Tesla T4 GPU |

### HPCA 적용 전후 비교

외부 조명을 차단하고 객체를 카메라 시야 중앙에 배치한 조건에서 측정한 논문의 최종 실험 결과입니다.

| 재질 | YOLOv8 단독 | HPCA 적용 | 변화 |
|---|---:|---:|---:|
| PET | 95.0% | 96.0% | +1.0%p |
| PE | 78.6% | 78.6% | 동일 |
| PP | 72.7% | 96.2% | +23.5%p |
| PS | 75.0% | 84.6% | +9.6%p |

- 논문 본문·결론에 제시된 최종 평균 분류 정확도: **약 88.9%**
- PP와 PS의 구분에 표준편차 기반 보조 판단을 적용하여 분류 정확도 개선
- PE는 별도의 표준편차 분류 기준을 적용하지 않아 기존 인식률 유지

> 위 수치는 특정 촬영 조건에서 측정한 실험 결과이며, 모든 조명·색상·제품에 대한 정확도를 의미하지 않습니다. 논문 초록에는 평균 88.8%가 기재되어 있으나, 이 문서는 최종 본문·결론과 포트폴리오의 88.9%를 기준으로 정리했습니다.

---

## 🛠️ 문제점 및 해결 과정

| 문제 | 원인 및 관찰 | 해결 방법 |
|---|---|---|
| PP와 PS 간 오분류 | 외형과 표면 특성이 유사하여 YOLO 예측만으로 구분하기 어려움 | 낮은 신뢰도의 PP·PS 예측에 ROI 표준편차 기준 적용 |
| 조명에 따른 측정값 변화 | 외부광과 표면 반사로 명도·표준편차가 불안정하게 측정됨 | 빛 가림막과 일정한 촬영 조명으로 환경 통제 |
| 객체 위치에 따른 성능 차이 | 비중앙 위치에서 일부 재질의 인식률 감소 | 카메라 시야 중앙을 기준으로 촬영 위치 설정 |
| 분류판과 투입부의 동작 시점 불일치 | 기구 이동 시간과 모터 명령 간격이 맞지 않음 | 반복 실험으로 각도와 대기 시간을 조정 |

---

## 🧱 프로젝트 구조

| 경로 | 설명 |
|---|---|
| `README.md` | 프로젝트 소개 및 실행 안내 |
| `raspberry_pi/plastic_sorter.py` | 카메라 입력, YOLO 추론, HPCA 판단, 상태 표시 및 명령 전송 |
| `arduino/sorting_controller/sorting_controller.ino` | 재질 명령 수신 및 서보모터 제어 |

Arduino 스케치는 폴더와 `.ino` 파일의 이름을 동일하게 구성했습니다.

---

## 💻 주요 코드 구성

### `raspberry_pi/plastic_sorter.py`

- 모델 경로, 화면 크기, 분류 임계값 등 설정값 관리
- Picamera2 영상 획득 및 YOLOv8 추론
- 객체 중앙 ROI의 명도·표준편차 계산
- 측정 이력 평균과 신뢰도를 활용한 최종 재질 판단
- 재질별 명령 전송 및 실시간 결과 표시

### `arduino/sorting_controller/sorting_controller.ino`

- `setup()`에서 서보모터 연결, 초기 위치 설정 및 시리얼 통신 시작
- `setInitialPos()`에서 모터 4개를 초기 각도로 복귀
- `loop()`에서 재질 명령 수신
- `E`, `T`, `P`, `S`에 따라 각 재질의 분류 동작 수행
- 동작 완료 후 남은 시리얼 수신 데이터 제거

---

## 🚀 실행 방법

### 1. Arduino 설정

1. Arduino IDE에서 `arduino/sorting_controller/sorting_controller.ino`를 엽니다.
2. 보드와 포트를 Arduino UNO에 맞게 선택합니다.
3. Servo 라이브러리를 사용할 수 있는지 확인하고 스케치를 업로드합니다.
4. 모터 배선과 전원을 확인한 뒤 Raspberry Pi에 USB로 연결합니다.

### 2. Raspberry Pi 설정

Raspberry Pi에서 카메라와 Picamera2가 동작하는 환경을 준비하고, 아래 Python 패키지를 설치합니다.

```bash
python3 -m pip install ultralytics opencv-python numpy pyserial
```

Picamera2는 Raspberry Pi OS의 카메라 환경에 맞게 별도로 준비해야 합니다.

### 3. 모델 경로 설정

학습 가중치 `best.pt`는 현재 제공된 소스 묶음에 포함되어 있지 않습니다. 가중치 파일을 준비한 뒤 `plastic_sorter.py`의 경로를 실제 위치로 변경합니다.

```python
MODEL_PATH = "/home/dogodog0401/best.pt"
```

### 4. 프로그램 실행

저장소 루트에서 실행합니다.

```bash
python3 raspberry_pi/plastic_sorter.py
```

실행 화면에서 `q`를 누르면 종료됩니다.

---

## 🎯 핵심 성과

- YOLOv8 기반 재질 인식과 Arduino 기구 제어를 연결한 자동 분류 시스템 구현
- 명도·표준편차 기반 HPCA로 낮은 신뢰도의 예측 결과 보완
- 최종 실험에서 PP 분류 정확도 **72.7% → 96.2%** 개선
- 영상 처리, 직렬 통신, 모터 제어를 연계한 임베디드 시스템 통합 경험
- 조명·객체 위치·표면 상태가 인식 성능에 미치는 영향을 실험으로 확인

---

## 🔧 한계 및 향후 개선

- 현재 명도·표준편차 임계값은 제한된 샘플과 촬영 환경을 기준으로 설정
- 라벨, 색상, 이물질, 외부광 변화에 대응할 수 있도록 데이터셋 확대 필요
- 환경에 따라 기준을 조정하는 적응형 임계값 검토
- 현재 코드는 검출 객체들이 측정 이력과 게이지를 공유하므로, 한 번에 하나의 물체를 투입하는 방식에 맞춰 구성
- 다중 객체 분류를 위해 객체별 측정 이력과 추적 로직 확장 필요

---

## 📎 참고 자료

- 프로젝트 논문: 「라즈베리파이 5와 YOLOv8에 기반한 실시간 플라스틱 폐기물 분류시스템」
- [시연 영상 보기](https://youtu.be/e9JKECBJB9w)


# YOUnique LoRA 학습 데이터셋 (전처리 완료본)

이 폴더는 YOUnique 그림체를 SDXL LoRA로 학습하기 위한 **전처리 완료 데이터셋**과 인수인계 자료입니다.
환경 구축과 전처리까지 완료되어 있고, **모델 학습과 평가는 인수받는 분이 진행**합니다.

---

## 1. 프로젝트 개요

### 전체 파이프라인

| 단계 | 내용 | 비고 |
|---|---|---|
| 1 | 사람 사진에서 특징 추출 | 별도 담당 |
| 2 | 특징을 캐릭터화하여 그림 생성 | 별도 담당 |
| 3 | 생성된 그림을 YOUnique 그림체로 변환 | **이 LoRA가 쓰이는 단계** (SDXL + LoRA + img2img + ControlNet) |
| 4 | 결과 출력 | 디스코드 봇으로 연동 (별도 진행) |

LoRA는 **3단계 전용**입니다. 사진을 캐릭터로 바꾸는 역할이 아니라, 이미 그려진 그림의 **그림체만 변환**합니다.

### 학습 목표 (그림체 정의)

굵고 불규칙한 손그림 선과 단순한 도형을 기반으로, 인간과 비인간의 경계 없이 다양한 캐릭터를 표현하는 그림체.

- **일관되게 학습할 요소**: 굵고 불규칙한 선, 단순화 방식, 흑백 중심 색상, 손그림 질감
- **다양하게 학습할 요소**: 캐릭터 개성(인간 여부, 외형, 얼굴 구조, 눈과 입, 신체 비율, 의상, 소품, 구도, 자세, 표정)
- 줄여야 할 반복 문제: 고양이·유령·별 모양 캐릭터 반복, 큰 원형 눈(O_O) 쏠림, 특정 헤어스타일·얼굴 구조 쏠림, 정면·상반신 구도 반복

---

## 2. 폴더 구조

```
lora_dataset\
├── img\
│   └── 2_youniquestyle\     ← 이미지 + 캡션(.txt)
└── README.md
```

- 폴더 이름 `2_youniquestyle`의 **`2`는 이미지당 epoch당 반복 횟수**, `youniquestyle`은 트리거 단어입니다.
- 학습 설정의 **Image folder는 `img`(상위 폴더)** 로 지정해야 합니다. `2_youniquestyle`을 직접 지정하면 안 됩니다.
- 반복 횟수는 폴더 이름의 숫자만 바꾸면 조정됩니다 (예: `3_youniquestyle`).

---

## 3. 데이터 정보

| 항목 | 값 |
|---|---|
| 이미지 수 | 153장 (PNG) |
| 해상도 | 짧은 변 453~1200px (600px 미만 19장) |
| 업스케일 | 완료 (도구/배율: **확인 필요**) |
| 배경 | 흰색 (**확인 필요**) |
| 제외한 이미지 | **확인 필요** (속옷·흡연 관련 태그가 붙은 이미지의 사용 여부 결정 후 기재) |
| 트리거 단어 | `youniquestyle` |

600px 미만 이미지는 `Don't upscale bucket resolution` 옵션을 켜면 억지로 확대되지 않고 작은 버킷에서 학습됩니다.

---

## 4. 캡션 정보

- 도구: kohya_ss WD14 Captioning (ONNX)
- 모든 캡션 맨 앞에 트리거 단어 `youniquestyle` 포함
- **제거한 화풍 태그** (그림체 특징이 트리거 단어에 묶이도록 의도적으로 제거):
  `monochrome, greyscale, lineart, sketch, simple background, white background, doodle, traditional media, black and white, solo, no lineart`
- **제거한 캐릭터 이름 태그** (WD14가 낙서를 기존 캐릭터로 오인식한 것):
  `pokemon (creature)`, 및 기존 애니·게임 캐릭터 이름 태그 다수
- 남겨둔 태그는 내용 설명용입니다 (자세, 소품, 표정, 눈·입 형태 등). 이는 "다양하게 학습할 요소"이므로 지우지 말 것.
- WD14 태그는 낙서풍 그림에서 부정확할 수 있습니다 (비인간 캐릭터에 `1girl` 부여 등). 필요시 일부 수동 점검 권장.

---

## 5. 데이터 균형 (WD14 태그 기준, 대략치)

| 항목 | 장수 | 비율 |
|---|---|---|
| 비인간형 (`no humans`) | 122 | 약 80% |
| 인간형 (`1girl`, `1boy` 등) | 약 23~28 | 약 15~18% |
| 사각형·점 눈 (`\|_\|`) | 51 | 약 33% |
| 정면 (`looking at viewer`) | 63 | 약 41% |
| 전신 (`full body`) | 43 | 약 28% |
| 별 모양 (`star (symbol)`) | 26 | 약 17% |
| 측면 (`from side`) | 1 | 약 1% |
| 위·아래 시점 (`from above`, `from below`) | 0 | 0% |

### 평가 시 주의사항

1. **인간형 캐릭터 그림을 반드시 테스트 세트에 포함할 것.**
   파이프라인 1단계가 사람 사진 기반이라 인간형 입력이 많을 텐데, 학습 데이터는 비인간형에 쏠려 있습니다.
   인간형 변환 결과가 약하거나 형태가 흐트러지면 **인간형 이미지 20~30장 보강**을 권장합니다.
2. **측면·항공 시점 보강은 우선순위 낮음.**
   변환(img2img + ControlNet) 용도에서는 구도가 입력 그림에서 오므로 영향이 작습니다.
   텍스트 프롬프트 생성에서 시점 프롬프트가 안 먹는 경우에만 해당 시점 이미지 10~20장 보강을 검토하세요.
3. 입력 그림(2단계 출력)이 **흰 배경의 단순한 선화에 가까울수록** 변환이 잘 됩니다.
   채색된 일러스트가 입력되면 그림체 격차가 커서 denoise를 높여야 하고, 그러면 원본 형태가 무너지기 쉽습니다.

---

## 6. 학습 환경 설치 (Windows, NVIDIA GPU 기준)

환경 폴더는 복사해도 다른 PC에서 작동하지 않으므로 **직접 설치**해야 합니다.

1. **Python과 Git 설치**
   - Python 설치 시 `Add Python to PATH` 체크
   - 지원 버전은 설치 전에 https://github.com/bmaltais/kohya_ss 의 README에서 확인
   - 작성 PC에서 사용한 버전: **확인 필요** (`python --version`)
2. **kohya_ss 설치** (경로에 한글·공백 없는 곳 권장, 예: `C:\AI`)
   ```
   git clone https://github.com/bmaltais/kohya_ss.git
   cd kohya_ss
   .\setup.bat
   ```
   - 메뉴에서 `1. Install kohya_ss GUI` 선택
   - 이전 torch 삭제 여부 질문에는 **No** (첫 설치 시)
   - 3번(Triton)은 학습이 깨질 수 있으니 선택하지 말 것
3. **실행**: `.\gui.bat` → 브라우저에서 `http://127.0.0.1:7860`
4. **SDXL 베이스 모델 다운로드** (약 7GB)
   - Hugging Face `stabilityai/stable-diffusion-xl-base-1.0` → `sd_xl_base_1.0.safetensors`
   - 영문 경로에 저장 (예: `C:\AI\models\`)
5. 이 데이터셋 폴더를 **영문 경로**에 압축 해제 (예: `C:\AI\lora_dataset`)

- 작성 PC 환경: RTX 4060 8GB, RAM 16GB, kohya_ss v26.0.0
- 최소 요구: **NVIDIA GPU, VRAM 8GB 이상**. 그보다 작으면 학습이 어렵습니다.
- 첫 설치 시 수 GB를 내려받으므로 시간이 걸립니다. 설치 중 페이지 파일 관련 오류가 나면 윈도우 가상 메모리 크기를 늘리세요.

---

## 7. 권장 학습 설정 (시작값, VRAM 8GB 기준)

kohya_ss GUI의 **LoRA 탭 → Training** 에서 설정합니다. (Dreambooth 탭이 아님)
버전에 따라 항목 이름과 위치가 다를 수 있으니 실제 화면에 맞춰 대응하세요.

### Model

| 항목 | 값 |
|---|---|
| Pretrained model name or path | `sd_xl_base_1.0.safetensors` 경로 |
| **SDXL Model** | 체크 |
| Trained Model output name | `younistyle_v1` 등 원하는 이름 |
| Save trained model as | safetensors |
| Save precision | bf16 |

### Folders

| 항목 | 값 |
|---|---|
| Image folder | `...\lora_dataset\img` (**상위 폴더**) |
| Output folder | 결과 저장 경로 (신규 생성) |
| Logging folder | 로그 경로 (신규 생성) |

### Parameters

| 항목 | 값 |
|---|---|
| LoRA type | Standard |
| Train batch size | 1 |
| Max train epochs | 8 |
| Save every N epochs | 1 (epoch별 비교용) |
| Mixed precision | bf16 |
| Optimizer | AdamW8bit (에러 시 Adafactor) |
| Learning rate (Unet) | 0.0001 |
| Text Encoder learning rate | 0 (Unet만 학습) |
| LR scheduler | cosine |
| Network Rank (Dimension) | 16 |
| Network Alpha | 8 |
| Max resolution | 768,768 |
| Enable buckets | 체크 |
| Don't upscale bucket resolution | 체크 |
| Cache latents | 체크 (Cache to disk도 체크) |
| Gradient checkpointing | 체크 |
| Cross attention | xformers 또는 sdpa |
| Shuffle caption | 체크 |
| Keep n tokens | 1 (맨 앞 `youniquestyle` 고정) |

- 총 스텝: 153장 × 2회 × 8 epoch ≈ **2,450 스텝**
- 소요 시간 예상: 8GB GPU 기준 1~2시간 안팎 (실제 속도는 첫 몇 분 로그로 확인)
- `Cache text encoder outputs`는 Shuffle caption과 함께 쓸 수 없으니, 쓰려면 Shuffle caption을 끌 것.

### 메모리 부족(Out of memory) 시, 위에서부터 하나씩

1. 해상도 768 → 640
2. Network Rank 16 → 8
3. Text Encoder 학습이 켜져 있다면 Unet만 학습으로 변경
4. 브라우저 등 다른 프로그램 모두 종료
5. AdamW8bit 에러 시 Optimizer를 Adafactor로 변경

### VRAM이 더 큰 GPU일 경우

VRAM 12GB 이상이면 해상도 1024, Rank 32, batch 2 등으로 올려볼 수 있습니다.

---

## 8. 평가 방법

1. **epoch별 파일 비교**: 중간 epoch(4~7번)이 가장 좋은 경우가 많습니다.
   너무 적게 학습되면 그림체가 약하고, 너무 많으면 학습 그림을 그대로 복사하거나 형태가 무너집니다.
2. **그림체 확인**: 프롬프트에 `youniquestyle`을 넣고 몇 장 생성 (LoRA weight 0.6~1.0)
3. **변환 평가 (본 용도)**: ComfyUI에서 `LoRA + img2img + ControlNet`
   - img2img denoise: 0.4~0.65 (낮을수록 원본 유지, 높을수록 화풍 강하게 적용)
   - ControlNet: Lineart 또는 Canny (원본 윤곽 고정)
4. **테스트 세트 구성**: 인간형, 동물형, 기하학형·추상형 입력을 모두 포함하고, 복잡한 입력도 일부 포함
5. **확인 항목**: 그림체 일치, 형태 유지, 선의 거친 질감 유지(지나치게 매끈하면 weight를 높이거나 스텝을 늘려 확인), 인간형 결과 품질

---

## 9. 알려진 한계와 참고사항

- 원본 이미지가 작아 업스케일한 데이터라, 아주 미세한 필치까지의 재현은 한계가 있습니다.
- 흑백 낙서풍으로 학습하므로 결과물도 흑백이 기본입니다. 색을 넣으려면 컬러 학습 데이터가 필요합니다.
- 복잡한 원본일수록 그림체로 변환될 때 디테일이 단순화되어 닮은 정도가 줄어들 수 있습니다.
- 학습 이미지의 사용 권한과 SDXL 베이스 모델 라이선스를 서비스 용도(상업 이용 여부)에 맞게 확인하세요.
- 서비스에서 사람 사진을 다루므로 사진 저장 여부, 보관 기간, 이용자 동의 방식 등 개인정보 처리 방침을 별도로 정해야 합니다.

---

## 10. 인수인계 체크리스트

- [ ] 이미지와 `.txt` 개수 일치 확인 (이미지 153 / 캡션 153)
- [ ] 캡션이 `youniquestyle, ...`로 시작하는지 확인
- [ ] 폴더 이름이 `2_youniquestyle`인지 확인
- [ ] 배경 순백 여부 확인
- [ ] 속옷·흡연 관련 이미지 사용 여부 결정
- [ ] 환경 설치 및 SDXL 베이스 모델 다운로드
- [ ] 학습 실행 및 epoch별 결과 비교
- [ ] 인간형 입력 포함 변환 평가

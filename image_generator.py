import torch
from pathlib import Path
from openai import OpenAI
from diffusers import StableDiffusionXLPipeline
from prompt import prompt_generate
from io import BytesIO

client = OpenAI()

# 어디서 실행하든(윈도우/맥) 이 파일 위치 기준으로 모델 폴더를 찾음
BASE_DIR = Path(__file__).resolve().parent
SDXL_DIR = BASE_DIR / "sdxl"
LORA_DIR = BASE_DIR / "models"

# 실행 환경에 맞는 장치 선택 (윈도우 CUDA / 맥 MPS / CPU)
if torch.cuda.is_available():
    device = "cuda"
    dtype = torch.float16
elif torch.backends.mps.is_available():
    device = "mps"
    dtype = torch.float32  # 맥에서는 float16이 검은 이미지를 만드는 경우가 있음
else:
    device = "cpu"
    dtype = torch.float32

pipe = StableDiffusionXLPipeline.from_pretrained(
    str(SDXL_DIR),
    torch_dtype=dtype,
    variant="fp16",  # sdxl 폴더에 fp16 가중치만 받았으므로 필요
    use_safetensors=True
).to(device)

if device == "mps":
    pipe.enable_attention_slicing()  # 메모리 사용량 절감

pipe.load_lora_weights(
    str(LORA_DIR),
    weight_name = "younistyle_v7.safetensors"
)

def image_generate(url, request):
    result = pipe(
        prompt=(
            "youniquestyle, "
            f"{prompt_generate(client, url, request)}, "
            "bold clean black outlines, consistent line thickness, "
            "flat solid colors, minimal shading, "
        ),
        # negative_prompt=(
        #     "highly detailed, intricate details, "
        #     "complex hair strands, detailed clothing folds, "
        #     "complex patterns, realistic rendering, "
        #     "thin sketchy lines, painterly texture"
        # ),
        guidance_scale=7.5,
        num_inference_steps=30
    ).images[0]

    # 이미지 저장
    # result.save("output.png")

    image_buffer = BytesIO()
    result.save(image_buffer, format="PNG")
    image_buffer.seek(0)

    return image_buffer
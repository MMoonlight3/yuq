import torch
from diffusers import StableDiffusionXLImg2ImgPipeline
from io import BytesIO
from PIL import Image

pipe = StableDiffusionXLImg2ImgPipeline.from_pretrained(
    "./sdxl",
    torch_dtype=torch.float16,
    # variant="fp16",
    use_safetensors=True
).to("cuda")

pipe.load_lora_weights(
    "./models",
    weight_name = "younistyle_v7.safetensors"
)

def image_transition(image):
    result = pipe(
        prompt=(
            "youniquestyle,"
            "bold clean black outlines, consistent line thickness, "
            "flat solid colors, minimal shading, "
        ),
        # negative_prompt=(
        #     "highly detailed, intricate details, "
        #     "complex hair strands, detailed clothing folds, "
        #     "complex patterns, realistic rendering, "
        #     "thin sketchy lines, painterly texture"
        # ),
        image=image,
        strength=1,
        guidance_scale=7.5,
        num_inference_steps=30
    ).images[0]

    result.save("output.png")
    # image_buffer = BytesIO()
    # result.save(image_buffer, format="PNG")
    # image_buffer.seek(0)

    # return image_buffer

# image_transition(Image.open("./profile.png"))

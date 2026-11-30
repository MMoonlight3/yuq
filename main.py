import os
import io
import sys
import asyncio
import logging

from pathlib import Path
from urllib.parse import urlsplit

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

if sys.version_info < (3, 10):
    raise RuntimeError("Python 3.10 이상이 필요합니다.")

load_dotenv(override=True) 

from younique import MakeImage  

TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = os.getenv("DISCORD_GUILD_ID")

MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10MB
MAX_REQUEST_LENGTH = 500
URL_TIMEOUT_SECONDS = 15
COOLDOWN_SECONDS = 30

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
ALLOWED_MIME_TYPES = {
    "image/png",
    "image/jpeg",
    "image/webp",
    "image/gif",
}

generation_semaphore = asyncio.Semaphore(2)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("YOUnique")

class YouniqueBot(commands.Bot):
    async def setup_hook(self):
        if GUILD_ID:
            guild = discord.Object(id=int(GUILD_ID))

            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)

            logger.info("테스트 서버 명령어 동기화 완료")
        else:
            await self.tree.sync()
            logger.info("전역 명령어 동기화 완료")


intents = discord.Intents.default()

bot = YouniqueBot(
    command_prefix="!",
    intents=intents
)


@bot.tree.error
async def on_app_command_error(
    interaction: discord.Interaction,
    error: app_commands.AppCommandError,
):
    if isinstance(error, app_commands.CommandOnCooldown):
        await interaction.response.send_message(
            f"너무 빨라요! {error.retry_after:.0f}초 후에 다시 시도해 주세요.",
            ephemeral=True
        )
        return

    logger.exception("명령어 처리 중 오류", exc_info=error)

def is_valid_image_url(url: str) -> bool:
    try:
        parsed = urlsplit(url.strip())

        return (
            parsed.scheme in {"http", "https"}
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
        )

    except ValueError:
        return False


# =====================================
# /make 명령어
# =====================================

@bot.tree.command(
    name="make",
    description="나만의 캐릭터를 생성합니다."
)
@app_commands.describe(
    photo="캐릭터로 만들 사진을 첨부하세요.",
    image_url="이미지 URL을 입력하세요. (사진 첨부와 둘 중 하나만)",
    user_request="(선택) 원하는 캐릭터의 특징이나 분위기를 작성하세요."
)
@app_commands.checks.cooldown(1, COOLDOWN_SECONDS, key=lambda i: i.user.id)
async def make(
    interaction: discord.Interaction,
    photo: discord.Attachment | None = None,
    image_url: str | None = None,
    user_request: str | None = None,
):

    image_url = image_url.strip() if image_url else None
    user_request = user_request.strip() if user_request else None

    if photo is None and image_url is None:
        await interaction.response.send_message(
            "사진 파일 또는 이미지 URL을 입력해 주세요.",
            ephemeral=True
        )
        return

    if photo is not None and image_url is not None:
        await interaction.response.send_message(
            "사진 첨부와 이미지 URL 중 하나만 입력해 주세요.",
            ephemeral=True
        )
        return

    # URL 검사
    if image_url and not is_valid_image_url(image_url):
        await interaction.response.send_message(
            "올바른 HTTP 또는 HTTPS URL을 입력해 주세요.",
            ephemeral=True
        )
        return

    if user_request and len(user_request) > MAX_REQUEST_LENGTH:
        await interaction.response.send_message(
            f"추가 요청은 {MAX_REQUEST_LENGTH}자 이하로 작성해 주세요.",
            ephemeral=True
        )
        return

    if photo:
        extension = Path(photo.filename).suffix.lower()
        mime_type = (photo.content_type or "").split(";")[0].strip().lower()

        if (
            extension not in ALLOWED_EXTENSIONS
            or mime_type not in ALLOWED_MIME_TYPES
        ):
            await interaction.response.send_message(
                "PNG, JPG, WEBP, GIF 이미지 파일만 사용할 수 있습니다.",
                ephemeral=True
            )
            return

        if photo.size > MAX_IMAGE_SIZE:
            await interaction.response.send_message(
                "이미지 크기는 10MB 이하로 제한됩니다.",
                ephemeral=True
            )
            return

    waiting_embed = discord.Embed(
        title="✨ YOUnique",
        description=(
            ("이미지와 요청사항을 접수했어요!\n\n" if user_request
             else "이미지를 접수했어요!\n\n")
            + "캐릭터 이미지를 생성하고 있습니다.\n"
            "완료되면 이 채널에서 멘션으로 알려드릴게요."
        ),
        color=0x303030
    )

    waiting_embed.add_field(
        name="입력 방식",
        value="사진 첨부" if photo else "이미지 URL",
        inline=False
    )

    if user_request:
        waiting_embed.add_field(
            name="추가 요청",
            value=user_request[:500],
            inline=False
        )

    waiting_embed.set_footer(
        text="YOUnique · Your appearance, Your imagination"
    )

    await interaction.response.send_message(
        embed=waiting_embed,
        allowed_mentions=discord.AllowedMentions.none()
    )

    filename = "younique_character.png"
    mention_rule = discord.AllowedMentions(users=[interaction.user])

    try:
        async with generation_semaphore:
            target_url = photo.url if photo else image_url

            result_image = await asyncio.to_thread(
                MakeImage, target_url, user_request or ""
            )

            buffer = io.BytesIO()
            result_image.save(buffer, format="PNG")
            buffer.seek(0)

        result_embed = discord.Embed(
            title="✨ 캐릭터 생성 완료!",
            description="당신만의 캐릭터가 완성되었습니다.",
            color=0x303030
        )
        result_embed.set_image(url=f"attachment://{filename}")
        result_embed.set_footer(
            text="YOUnique · Your appearance, Your imagination"
        )

        await interaction.channel.send(
            content=interaction.user.mention,
            embed=result_embed,
            file=discord.File(buffer, filename=filename),
            allowed_mentions=mention_rule,
        )

    except Exception:
        logger.exception("캐릭터 생성 중 오류 발생")
        await interaction.channel.send(
            f"{interaction.user.mention} 캐릭터 생성 중 문제가 발생했습니다. "
            "잠시 후 다시 시도해 주세요.",
            allowed_mentions=mention_rule,
        )

if __name__ == "__main__":
    if not TOKEN:
        raise RuntimeError(
            "DISCORD_TOKEN이 설정되지 않았습니다. .env 파일을 확인하세요."
        )

    bot.run(TOKEN)
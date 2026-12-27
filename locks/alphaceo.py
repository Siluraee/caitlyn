
from ai import alpha_rephrase


async def ai_transform(text, intensity=3):

    result = await alpha_rephrase(
        text,
        intensity
    )

    if result is not None:
        return result

    return transform(text, intensity)


async def setup(bot):

    bot.register_lock(
        key="alphaceo",
        name="alphaceo",
        description="a true leader never follows.",
        transform=ai_transform,
        supports_intensity=True
    )

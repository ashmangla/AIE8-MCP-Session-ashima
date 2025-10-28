import random

class FortuneCookie:
    """A fun random fortune generator — like cracking open a digital cookie!"""

    FORTUNES = [
        "A fresh start will put you on your way.",
        "You will find luck where you least expect it.",
        "Your ability for accomplishment will follow with success.",
        "Adventure can be real happiness.",
        "Courage is not the absence of fear; it is the conquest of it.",
        "You are about to bridge the gap between vision and execution.",
        "All things Data — from lemon tea to exabytes — will favor you soon.",
        "Your insight today sparks an idea that changes tomorrow.",
        "A new opportunity will present itself — take it.",
        "The best way to predict the future is to create it."
    ]

    def __init__(self):
        self.fortune = self._get_fortune()

    def _get_fortune(self) -> str:
        return random.choice(self.FORTUNES)

    def __str__(self):
        return f"🥠 Fortune: {self.fortune}"

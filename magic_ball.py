import random

class Magic8Ball:
    """A simple Magic 8-Ball simulator that gives random responses to questions."""

    RESPONSES = [
        "It is certain.",
        "Without a doubt.",
        "You may rely on it.",
        "Yes – definitely.",
        "It is decidedly so.",
        "As I see it, yes.",
        "Most likely.",
        "Outlook good.",
        "Yes.",
        "Signs point to yes.",
        "Reply hazy, try again.",
        "Ask again later.",
        "Better not tell you now.",
        "Cannot predict now.",
        "Concentrate and ask again.",
        "Don’t count on it.",
        "My reply is no.",
        "My sources say no.",
        "Outlook not so good.",
        "Very doubtful."
    ]

    def __init__(self, question: str):
        self.question = question.strip()
        self.response = self._get_response()

    def _get_response(self) -> str:
        return random.choice(self.RESPONSES)

    def __str__(self):
        return f"🎱 You asked: '{self.question}'\nAnswer: {self.response}"

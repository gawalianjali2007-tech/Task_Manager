
import random

QUOTES = [
    "Small steps every day lead to big results.",
    "Consistency is more important than perfection.",
    "Your future is created by what you do today.",
    "Dream big. Start small. Act now.",
    "Progress, not perfection.",
    "Focus on your goals, not your obstacles.",
    "Every expert was once a beginner.",
    "Believe in your ability to improve.",
    "One task at a time. One step at a time.",
    "Discipline creates freedom."
]

def get_daily_quote():
    random.seed(__import__("datetime").date.today().toordinal())
    return random.choice(QUOTES)

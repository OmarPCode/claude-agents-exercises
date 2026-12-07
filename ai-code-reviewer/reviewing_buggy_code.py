from dotenv import load_dotenv
import anthropic

load_dotenv()

client = anthropic.Anthropic()

buggy_code = """
def add(a, b):
    return a - b
"""

response = client.messages.create(
    model="claude-sonnet-5",
    max_tokens=2048,
    system="You are a terse senior code reviewer. Give feedback in one paragraph.",
    messages=[
        {"role": "user", "content": f"Review this code:\n{buggy_code}"},
    ],
)

for block in response.content:
    if block.type == "text":
        print(block.text)
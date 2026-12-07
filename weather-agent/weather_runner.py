import anthropic
from anthropic import beta_tool
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()


@beta_tool
def get_weather(city: str) -> str:
    """Get today's current weather for a city.

    Args:
        city: The city to check.
    """
    print(f"  [tool] get_weather({city})")
    return f"Today in {city}: 28F, snow flurries"


@beta_tool
def get_forecast(city: str) -> str:
    """Get the weather forecast for the next few days for a city.

    Args:
        city: The city to check.
    """
    print(f"  [tool] get_forecast({city})")
    return f"Next days in {city}: 35F, 45F, 55F, sunny"


runner = client.beta.messages.tool_runner(
    model="claude-sonnet-5",
    max_tokens=1024,
    tools=[get_weather, get_forecast],
    messages=[
        {
            "role": "user",
            "content": "I'm packing for a three-day trip to Denver. "
            "What's the weather today and over the next few days?",
        }
    ],
)

turn = 0
for message in runner:
    turn += 1
    print(f"\n--- Turn {turn} ---")
    print("stop_reason:", message.stop_reason)
    for block in message.content:
        if block.type == "tool_use":
            print("  Claude asks:", block.name, block.input)
    final = message

print("\n=== Final answer ===")
for block in final.content:
    if block.type == "text":
        print(block.text)



        
import json

import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

WEATHER = {
    "Monterey": {"temp_f": 58, "conditions": "overcast"},
    "Napa": {"temp_f": 75, "conditions": "sunny"},
    "Lake Tahoe": {"temp_f": 40, "conditions": "snow"},
    "Santa Cruz": {"temp_f": 65, "conditions": "partly cloudy"},
}

weather_tool = {
    "name": "get_weather",
    "description": "Get the current weather for a city.",
    "input_schema": {
        "type": "object",
        "properties": {
            "city": {"type": "string", "description": "City name"},
        },
        "required": ["city"],
    },
}


def get_weather(city):
    if city in WEATHER:
        return json.dumps(WEATHER[city])
    return json.dumps({"error": f"unknown city: {city}"})


messages = [
    {
        "role": "user",
        "content": "Plan a road trip out of San Francisco with two stops, "
        "weighing weather and drive time.",
    }
]

for turn in range(1, 11):
    response = client.messages.create(
        model="claude-sonnet-5",
        max_tokens=16000,
        thinking={"type": "adaptive", "display": "summarized"},
        output_config={"effort": "high"},
        tools=[weather_tool],
        messages=messages,
    )
    print(f"\n========== Turn {turn} ==========")
    print("stop_reason:", response.stop_reason)

    tool_results = []
    for block in response.content:
        if block.type == "thinking":
            print("\n[thinking]\n" + block.thinking)
        elif block.type == "text":
            print("\n[text]\n" + block.text)
        elif block.type == "tool_use":
            result = get_weather(block.input["city"])
            print(f"\n[tool] get_weather({block.input['city']}) = {result}")
            tool_results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                }
            )

    if response.stop_reason != "tool_use":
        break

    messages.append({"role": "assistant", "content": response.content})
    messages.append({"role": "user", "content": tool_results})

print("\nTokens used:", response.usage.input_tokens, "in /", response.usage.output_tokens, "out")

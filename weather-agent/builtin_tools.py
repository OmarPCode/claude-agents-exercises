import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()


def show_blocks(response):
    """Print every block in the response."""
    print("stop_reason:", response.stop_reason)
    for block in response.content:
        print(f"\n[{block.type}]")

        if block.type == "server_tool_use":
            print("  name: ", block.name)
            print("  input:", block.input)

        elif block.type == "web_search_tool_result":
            if isinstance(block.content, list):
                for result in block.content[:3]:
                    print("  -", result.title)
                    print("   ", result.url)
            else:
                print("  search error:",
                      block.content.error_code)

        elif block.type in (
            "code_execution_tool_result",
            "bash_code_execution_tool_result",
        ):
            result = block.content
            if result.type in (
                "code_execution_result",
                "bash_code_execution_result",
            ):
                print("  stdout:", result.stdout)
                if result.return_code != 0:
                    print("  stderr:", result.stderr)
            elif result.type == (
                "encrypted_code_execution_result"
            ):
                # Only Claude can read this output
                print("  stdout: (encrypted)")
                print("  return_code:",
                      result.return_code)
                if result.stderr:
                    print("  stderr:", result.stderr)
            else:
                print("  code error:",
                      result.error_code)

        elif block.type == "text":
            print(block.text)
            if block.citations:
                n = len(block.citations)
                print(f"  ({n} citation(s))")

    if response.stop_reason == "pause_turn":
        print("\nPaused: server loop hit its limit.")


# Exercise 1: web search
print("========== WEB SEARCH ==========")
search_response = client.messages.create(
    model="claude-sonnet-5",
    max_tokens=4000,
    tools=[{
        "type": "web_search_20260209",
        "name": "web_search",
    }],
    messages=[{
        "role": "user",
        "content": "What is the weather forecast "
        "for Mexico City this weekend? "
        "Answer in two sentences.",
    }],
)
show_blocks(search_response)

# Exercise 2: code execution
print("\n\n========== CODE EXECUTION ==========")
code_response = client.messages.create(
    model="claude-sonnet-5",
    max_tokens=4000,
    tools=[{
        "type": "code_execution_20260120",
        "name": "code_execution",
    }],
    messages=[{
        "role": "user",
        "content": "Calculate the mean and "
        "standard deviation of "
        "[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]",
    }],
)
show_blocks(code_response)

s = search_response.usage
c = code_response.usage
print("\nTokens search:", s.input_tokens,
      "in /", s.output_tokens, "out")
print("Tokens code:  ", c.input_tokens,
      "in /", c.output_tokens, "out")
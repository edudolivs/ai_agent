import sys
import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import call_function, available_functions

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

if not api_key:
    raise RuntimeError("API key could not be found")

def main():
    messages: list[genai.types.Content] = [
        genai.types.Content(role="user", parts=[genai.types.Part(text=args.user_prompt)])
    ]

    config = types.GenerateContentConfig(
        tools=[available_functions],
        system_instruction=system_prompt
    )

    generate_content(client, messages, args.verbose)


def generate_content(
    client: genai.Client, messages: list[types.Content], verbose: bool
) -> None:
    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt
            ),
        )

        if not response.usage_metadata:
            raise RuntimeError("API request failed")

        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        if not response.function_calls:
            print(f"Response:{response.text}")
            return

        func_results = []
        for func_call in response.function_calls:
            func_return = call_function(func_call, verbose)
            if (
                not func_return.parts
                or not func_return.parts[0].function_response or
                not func_return.parts[0].function_response.response
            ):
                raise RuntimeError(f"Empty function response for {function_call.name}")
            if args.verbose:
                print(f"-> {func_return.parts[0].function_response.response}")
            func_results.append(func_return.parts[0])

        messages.append(types.Content(role="user", parts=func_results))

    print("Error: Agent reached max iterations")
    sys.exit(1)



if __name__ == "__main__":
    main()

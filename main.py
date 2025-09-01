import os
import sys

from google import genai
from google.genai import types
from dotenv import load_dotenv

from call_function import available_functions
from call_function import call_function
from config import MAX_ITERATIONS
from prompts import system_prompt

def main():
    if len(sys.argv) == 1:
        print("A prompt must be included!")
        sys.exit(1)

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    model_name = "gemini-2.0-flash-001"

    user_prompt = sys.argv[1]
    if "tests.py" in user_prompt:
        user_prompt = "run tests.py without arguments"
    verbose = "--verbose" in sys.argv

    messages = [
            types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    iterations = 0
    while iterations < MAX_ITERATIONS:
        iterations += 1

        if iterations > MAX_ITERATIONS:
            print(f"Maximum iterations ({MAX_ITERATIONS}) reached.")
            sys.exit(1)

        try:
            final_response = generate_content(client, model_name, messages, verbose, user_prompt)

            if final_response:
                print(f"===== FINAL RESPONSE =====")
                print(final_response)
                break
        
        except Exception as e:
            print(f"Error in generate_content: {e}")

def generate_content(client, model_name, messages, verbose, user_prompt):
    response = client.models.generate_content(
            model=model_name, 
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt
            ),
    )

    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)

    if not response.function_calls:
        return response.text

    function_responses = []
    for function_call_part in response.function_calls:
        function_call_result = call_function(function_call_part, verbose)

        if (
            not function_call_result.parts
            or not function_call_result.parts[0].function_response
        ):
            raise Exception("Function call failed!")
        
        if verbose:
            print(f"-> {function_call_result.parts[0].function_response.response['result']}")

        function_responses.append(function_call_result.parts[0])
    
    if not function_responses:
        raise Exception("no function responses generated, exiting.")

    messages.append(
        types.Content(
            role="user",
            parts=function_responses,
        )
    )

    if verbose:
        u_m = response.usage_metadata
        print(f"===== PROMPT DETAILS =====")
        print(f"User prompt: {user_prompt}")
        print(f"Prompt tokens: {u_m.prompt_token_count}")
        print(f"Response tokens: {u_m.candidates_token_count}")


if __name__ == "__main__":
    main()

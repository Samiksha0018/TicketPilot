
import os
import json
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types


# =====================================================
# STEP 1: LOAD API KEY AND CONNECT TO GEMINI
# =====================================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "Gemini API key not found. Please check your .env file."
    )

client = genai.Client(api_key=api_key)

# Current stable Flash model
MODEL = "gemini-3.8-flash"


# =====================================================
# STEP 2: CREATE FAKE ORDER DATABASE
# =====================================================

orders = {
    "A123": {"customer": "Rahul", "status": "Shipped"},
    "A124": {"customer": "Priya", "status": "Processing"},
    "A125": {"customer": "Amit", "status": "Delivered"},
    "A126": {"customer": "Sneha", "status": "Out for delivery"},
    "A127": {"customer": "Rohan", "status": "Cancelled"},
    "A128": {"customer": "Neha", "status": "Processing"}
}


# =====================================================
# STEP 3: CREATE PYTHON TOOL FUNCTION
# =====================================================

def lookup_order_status(order_id: str) -> dict:

    order_id = order_id.strip().upper()

    if order_id in orders:
        return {
            "order_id": order_id,
            **orders[order_id]
        }

    return {
        "error": f"Order {order_id} not found."
    }


# =====================================================
# STEP 4: DEFINE TOOL SCHEMA
# =====================================================

order_function = types.FunctionDeclaration(
    name="lookup_order_status",
    description=(
        "Look up the shipping status of an order "
        "using its unique order ID."
    ),
    parameters_json_schema={
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "Order ID, for example A123"
            }
        },
        "required": ["order_id"]
    }
)

order_tool = types.Tool(
    function_declarations=[order_function]
)


# =====================================================
# STEP 5: CREATE RETRY FUNCTION
# =====================================================

def generate_with_retry(**kwargs):

    for attempt in range(3):

        try:
            return client.models.generate_content(**kwargs)

        except Exception as error:

            error_message = str(error)

            if "503" in error_message and attempt < 2:

                wait_time = 2 ** (attempt + 1)

                print(
                    f"\nGemini is busy. Retrying in "
                    f"{wait_time} seconds..."
                )

                time.sleep(wait_time)

            else:
                raise


# =====================================================
# STEP 6: ASK GEMINI
# =====================================================

def ask_gemini(question):

    print("\nUSER QUESTION:")
    print(question)

    # Send question to Gemini
    response = generate_with_retry(
        model=MODEL,
        contents=question,
        config=types.GenerateContentConfig(
            tools=[order_tool],
            system_instruction=(
                "You are TicketPilot, an AI order tracking assistant. "
                "For every order status question, use the "
                "lookup_order_status tool. Never guess order details. "
                "Explain the returned result clearly."
            ),
            temperature=0
        )
    )

    # =================================================
    # STEP 7: DISPLAY RAW GEMINI RESPONSE
    # =================================================

    print("\nRAW GEMINI RESPONSE:")
    print(response)

    # Check whether Gemini requested a tool
    function_calls = response.function_calls

    if not function_calls:

        print("\nFINAL AI ANSWER:")
        print(response.text or "Gemini did not return a text response.")
        return

    # Preserve the original question and tool request
    conversation = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text=question)
            ]
        ),
        response.candidates[0].content
    ]

    # =================================================
    # STEP 8: EXECUTE PYTHON FUNCTION
    # =================================================

    for function_call in function_calls:

        print("\nTOOL CALL DETECTED!")

        print("Tool name:", function_call.name)
        print("Arguments:", function_call.args)

        if function_call.name == "lookup_order_status":

            result = lookup_order_status(
                **dict(function_call.args)
            )

        else:

            result = {
                "error": "Unknown tool requested."
            }

        print("\nPYTHON FUNCTION RESULT:")

        print(json.dumps(result, indent=4))

        # =============================================
        # STEP 9: SEND TOOL RESULT BACK TO GEMINI
        # =============================================

        function_response = types.Part.from_function_response(
            name=function_call.name,
            response={
                "result": result
            }
        )

        conversation.append(
            types.Content(
                role="tool",
                parts=[function_response]
            )
        )

    # =================================================
    # STEP 10: GET FINAL AI RESPONSE
    # =================================================

    final_response = generate_with_retry(
        model=MODEL,
        contents=conversation,
        config=types.GenerateContentConfig(
            tools=[order_tool],
            temperature=0
        )
    )

    print("\nFINAL AI ANSWER:")

    print(
        final_response.text
        or "Gemini did not return a final text response."
    )


# =====================================================
# STEP 11: RUN APPLICATION
# =====================================================

if __name__ == "__main__":

    print("=" * 50)
    print("       TICKETPILOT AI ORDER ASSISTANT")
    print("=" * 50)

    question = input("\nAsk about your order: ")

    try:

        ask_gemini(question)

    except Exception as error:

        print("\nERROR OCCURRED:")
        print(error)

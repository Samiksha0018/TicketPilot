
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load API key
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Check your .env file."
    )

client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.8-flash"

# Sample order database
ORDERS = {
    "A123": {
        "customer": "Rahul",
        "status": "Shipped",
        "product": "Laptop",
        "delivery": "2 January 2027"
    },
    "A124": {
        "customer": "Priya",
        "status": "Processing",
        "product": "Headphones",
        "delivery": "4 January 2027"
    },
    "A125": {
        "customer": "Amit",
        "status": "Delivered",
        "product": "Smartphone",
        "delivery": "30 December 2026"
    },
    "A126": {
        "customer": "Sneha",
        "status": "Out for delivery",
        "product": "Smartwatch",
        "delivery": "31 December 2026"
    },
    "A127": {
        "customer": "Rohan",
        "status": "Cancelled",
        "product": "Keyboard",
        "delivery": "Not applicable"
    },
    "A128": {
        "customer": "Neha",
        "status": "Processing",
        "product": "Mouse",
        "delivery": "5 January 2027"
    }
}


# Python tool function
def lookup_order_status(order_id: str) -> dict:
    order_id = order_id.strip().upper()

    if order_id in ORDERS:
        return {
            "success": True,
            "order_id": order_id,
            **ORDERS[order_id]
        }

    return {
        "success": False,
        "order_id": order_id,
        "message": "Order ID not found."
    }


# Gemini function declaration
lookup_tool = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="lookup_order_status",
            description="Find the current status and details of an order.",
            parameters={
                "type": "OBJECT",
                "properties": {
                    "order_id": {
                        "type": "STRING",
                        "description": "The customer's order ID"
                    }
                },
                "required": ["order_id"]
            }
        )
    ]
)


def ask_gemini(question: str):

    response = client.models.generate_content(
        model=MODEL,
        contents=question,
        config=types.GenerateContentConfig(
            tools=[lookup_tool],
            system_instruction=(
                "You are TicketPilot, a helpful order tracking assistant. "
                "Use the lookup_order_status tool whenever the user asks "
                "about a specific order. Never invent order information. "
                "Explain the result in simple, friendly language."
            )
        )
    )

    order_result = None

    # Check whether Gemini requested a tool call
    function_calls = response.function_calls

    if function_calls:
        conversation = [response.candidates[0].content]

        for function_call in function_calls:
            if function_call.name == "lookup_order_status":
                order_result = lookup_order_status(
                    function_call.args["order_id"]
                )

                function_response = types.Part.from_function_response(
                    name="lookup_order_status",
                    response=order_result
                )

                conversation.append(
                    types.Content(
                        role="tool",
                        parts=[function_response]
                    )
                )

        final_response = client.models.generate_content(
            model=MODEL,
            contents=conversation,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "Explain the returned order information clearly. "
                    "Do not add details that are not in the tool result."
                )
            )
        )

        answer = final_response.text

    else:
        answer = response.text

    return answer, order_result

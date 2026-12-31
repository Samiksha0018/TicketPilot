# TicketPilot – AI-Powered Order Tracking Assistant

## About the Project

TicketPilot is a Python-based AI order tracking assistant that uses Google's Gemini API and Function Calling to retrieve order information from a predefined database.

Instead of guessing order details, the AI calls a custom Python function to retrieve the actual order status and generates a natural-language response.

## Features

- AI-powered order tracking
- Gemini API integration
- LLM Function Calling
- Custom Python tool function
- JSON tool schema
- Fake order database with six sample orders
- Handles unknown order IDs
- Automatic retry for temporary API errors

## Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- JSON
- Python-dotenv
- LLM Function Calling

## Project Structure

```text
TicketPilot/
├── main.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Samiksha0018/TicketPilot.git
cd TicketPilot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API key

Create a `.env` file:

```text
GEMINI_API_KEY=your_api_key_here
```

Never share or upload your API key.

### 6. Run the application

```bash
python main.py
```

## Sample Test Cases

| Order ID | Customer | Status |
|---|---|---|
| A123 | Rahul | Shipped |
| A124 | Priya | Processing |
| A125 | Amit | Delivered |
| A126 | Sneha | Out for delivery |
| A127 | Rohan | Cancelled |
| A128 | Neha | Processing |

Unknown order IDs return an appropriate error.

## How Function Calling Works

1. User asks a question about an order.
2. Gemini identifies the required tool.
3. Gemini sends the function name and arguments.
4. Python executes `lookup_order_status()`.
5. The function returns order information.
6. The result is sent back to Gemini.
7. Gemini generates a natural-language response.

## Learning Outcomes

- Understanding LLM Function Calling.
- Defining custom tool schemas.
- Connecting Python functions with an LLM.
- Handling API responses and errors.
- Working with environment variables and API security.

## Project Information

**Internship:** Skill-Me-In – Week 1 Task  
**Project:** TicketPilot – AI-Powered Order Tracking Assistant  
**Developer:** Samiksha Aindwad

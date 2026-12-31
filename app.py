
import streamlit as st
from backend import ask_gemini, lookup_order_status

# Page configuration
st.set_page_config(
    page_title="TicketPilot | Order Tracking",
    page_icon="📦",
    layout="centered"
)

# Custom CSS
st.markdown("""
<style>
    .stApp {
        background-color: #0b1120;
        color: #ffffff;
    }

    .main-title {
        font-size: 42px;
        font-weight: 800;
        color: #60a5fa;
        text-align: center;
    }

    .subtitle {
        text-align: center;
        color: #94a3b8;
        font-size: 16px;
        margin-bottom: 30px;
    }

    .order-card {
        background: #172033;
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 22px;
        margin-top: 20px;
    }

    .status {
        color: #38bdf8;
        font-size: 24px;
        font-weight: bold;
    }

    .footer {
        text-align: center;
        color: #64748b;
        margin-top: 50px;
        font-size: 13px;
    }
</style>
""", unsafe_allow_html=True)

# Session state
if "history" not in st.session_state:
    st.session_state.history = []

# Header
st.markdown(
    '<div class="main-title">📦 TicketPilot</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your AI-powered order tracking assistant</div>',
    unsafe_allow_html=True
)

st.divider()

st.markdown("### Track your order")
st.write("Enter your order ID to check its latest status.")

# Input
order_id = st.text_input(
    "Order ID",
    placeholder="Example: A123"
)

# Tracking button
if st.button("🔍 Track Order", use_container_width=True):

    if not order_id.strip():
        st.warning("Please enter an order ID.")

    else:
        with st.spinner("Checking your order..."):

            try:
                # Check order directly
                result = lookup_order_status(order_id)

                if result["success"]:

                    question = (
                        f"Please explain the current status of order "
                        f"{order_id.strip().upper()} using the order "
                        f"tracking tool."
                    )

                    answer, tool_result = ask_gemini(question)

                    st.success("Order found!")

                    st.markdown(
                        f"""
                        <div class="order-card">
                            <h3>Order {result['order_id']}</h3>
                            <p>Customer: {result['customer']}</p>
                            <p>Product: {result['product']}</p>
                            <p class="status">{result['status']}</p>
                            <p>Expected delivery: {result['delivery']}</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    st.markdown("### 🤖 TicketPilot AI Assistant")
                    st.info(answer)

                    st.session_state.history.insert(
                        0,
                        {
                            "order_id": result["order_id"],
                            "status": result["status"]
                        }
                    )

                else:
                    st.error("Order ID not found. Please check and try again.")

            except Exception as e:
                st.error("Something went wrong while tracking your order.")
                st.caption(f"Technical details: {e}")

# Recent tracking history
st.divider()
st.markdown("### 🕘 Recent tracking history")

if st.session_state.history:

    for item in st.session_state.history[:5]:
        st.write(
            f"📦 **{item['order_id']}** — {item['status']}"
        )

else:
    st.caption("Your recent searches will appear here.")

# Sample order IDs
with st.expander("View sample order IDs"):
    st.write("A123, A124, A125, A126, A127, A128")

# Footer
st.markdown(
    '<div class="footer">TicketPilot | Built with Python, Streamlit & Gemini AI</div>',
    unsafe_allow_html=True
)


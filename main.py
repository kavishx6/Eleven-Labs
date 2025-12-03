from fastapi import FastAPI, HTTPException, Request
import uvicorn
import os
from dotenv import load_dotenv
from pyngrok import ngrok
from database.qdrant_client import QdrantDB
from models.schemas import QuestionRequest

load_dotenv()

app = FastAPI(title="Voice Agent API", version="1.0.0")
db = QdrantDB()


@app.post("/products")
def get_products(request: QuestionRequest):
    """Get product information based on user question"""
    try:
        return db.search_products(request.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/faqs")
def get_faqs(request: QuestionRequest):
    """Get FAQ answers based on user question"""
    try:
        return db.search_faqs(request.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ...existing code...

@app.post("/order-status")
async def get_order_status(request: Request):
    """Get order status information"""
    try:
        body = await request.json()
        order_number = body.get("order_number", "")
        email = body.get("email", "")
        
        # Check if both required fields are present
        missing_fields = []
        if not order_number:
            missing_fields.append("order number")
        if not email:
            missing_fields.append("email address")
        
        if missing_fields:
            fields_text = " and ".join(missing_fields)
            return {
                "answer": f"I need your {fields_text} to check the order status. Could you please provide that information?",
                "status": "missing_information",
                "missing_fields": missing_fields
            }
        
        # Hardcoded response with order number and email
        return {
            "answer": f"I've verified your order {order_number} for email {email}.",
            "order_number": order_number,
            "email": email,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ...existing code...


@app.post("/order-return")
async def get_order_return(request: Request):
    """Get order return information"""
    try:
        body = await request.json()
        order_number = body.get("order_number", "")
        
        if not order_number:
            return {
                "answer": "I need your order number to process the return. Could you please provide your order number?",
                "status": "missing_order_number"
            }
        
        # Hardcoded response with order number
        return {
            "answer": f"I've initiated the return process for order {order_number}",
            "order_number": order_number
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------
# NGROK STARTUP
# -----------------------------
if __name__ == "__main__":
    # Start ngrok tunnel on port 8000
    public_url = ngrok.connect(8000)
    print(f"✅ Public URL: {public_url.public_url}")
    print("🚀 FastAPI server running...")

    # Run the app
    uvicorn.run(app, host="0.0.0.0", port=8000)
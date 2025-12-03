from fastapi import FastAPI, HTTPException, Request
from dotenv import load_dotenv
from database.qdrant_client import QdrantDB
from models.schemas import QuestionRequest

load_dotenv()

app = FastAPI(title="Voice Agent API", version="1.0.0")
db = QdrantDB()


@app.post("/products")
def get_products(request: QuestionRequest):
    try:
        return db.search_products(request.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/faqs")
def get_faqs(request: QuestionRequest):
    try:
        return db.search_faqs(request.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/order-status")
async def get_order_status(request: Request):
    try:
        body = await request.json()
        order_number = body.get("order_number", "")
        email = body.get("email", "")
        
        missing_fields = []
        if not order_number:
            missing_fields.append("order number")
        if not email:
            missing_fields.append("email address")
        
        if missing_fields:
            fields_text = " and ".join(missing_fields)
            return {
                "answer": f"I need your {fields_text} to check the order status.",
                "status": "missing_information",
                "missing_fields": missing_fields
            }

        return {
            "answer": f"I've verified your order {order_number} for {email}.",
            "order_number": order_number,
            "email": email,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/order-return")
async def get_order_return(request: Request):
    try:
        body = await request.json()
        order_number = body.get("order_number", "")
        
        if not order_number:
            return {
                "answer": "I need your order number to process the return.",
                "status": "missing_order_number"
            }

        return {
            "answer": f"I've started the return process for order {order_number}.",
            "order_number": order_number
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

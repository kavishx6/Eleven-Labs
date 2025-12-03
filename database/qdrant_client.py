from qdrant_client import QdrantClient
from openai import OpenAI
import os
from typing import List


class QdrantDB:
    def __init__(self):
        self.qdrant = QdrantClient(
            url=os.getenv("QDRANT_URL"),
            api_key=os.getenv("QDRANT_API_KEY")
        )
        self.openai = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
    def get_embedding(self, text: str) -> List[float]:
        """Generate embeddings using OpenAI"""
        response = self.openai.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        return response.data[0].embedding
    
    def search_products(self, question: str) -> dict:
        """Search products collection"""
        vector = self.get_embedding(question)
        results = self.qdrant.query_points(
            collection_name="orders",
            query=vector,
            limit=3
        ).points
        
        if not results:
            return {"answer": "I couldn't find any products matching your question."}
        
        # Format results for voice response
        products = []
        for result in results:
            products.append(result.payload)
        
        return {
            "answer": self._format_products(products),
            "products": products
        }
    
    def search_faqs(self, question: str) -> dict:
        """Search FAQs collection"""
        vector = self.get_embedding(question)
        results = self.qdrant.query_points(
            collection_name="faq",
            query=vector,
            limit=1
        ).points
        
        if not results or not results[0].payload:
            return {"answer": "I don't have an answer for that question."}
        
        return {
            "answer": results[0].payload.get("answer", "No answer found."),
            "question": results[0].payload.get("question", question)
        }
    
    def _format_products(self, products: List[dict]) -> str:
        """Format products for voice response"""
        if not products:
            return "I couldn't find any products."
        
        if len(products) == 1:
            p = products[0]
            name = p.get('name', 'Product')
            desc = p.get('description', '')
            return f"{name}: {desc}"
        
        response = f"I found {len(products)} products: "
        items = []
        for p in products:
            name = p.get('name', 'Product')
            desc = p.get('description', '')
            items.append(f"{name} - {desc}")
        
        return response + ", ".join(items) + "."
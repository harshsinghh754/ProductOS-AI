
from collections import Counter
import requests


def generate_product_insights(feedback_records):
    """Analyse customer feedback and generate product insights."""

    if not feedback_records:
        return {
            "summary": "No customer feedback available.",
            "total_feedback": 0,
            "sentiment_breakdown": {},
            "top_categories": [],
            "recommendations": []
        }

    sentiment_counts = Counter(
        item.sentiment or "Unclassified"
        for item in feedback_records
    )

    category_counts = Counter(
        item.category or "Other"
        for item in feedback_records
    )

    total_feedback = len(feedback_records)

    top_categories = [
        {"category": category, "count": count}
        for category, count in category_counts.most_common(3)
    ]

    recommendations = []

    for category, count in category_counts.most_common(3):

        if category == "Performance":
            recommendation = "Investigate application speed and reliability."

        elif category == "Content":
            recommendation = "Review learning content and improve content quality."

        elif category == "User Experience":
            recommendation = "Simplify navigation and improve user experience."

        elif category == "Access":
            recommendation = "Investigate login and accessibility issues."

        elif category == "Payments":
            recommendation = "Review payment flow and transaction issues."

        else:
            recommendation = "Investigate customer feedback in this category."

        recommendations.append({
            "category": category,
            "feedback_count": count,
            "recommendation": recommendation
        })

    return {
        "summary": f"Analysed {total_feedback} customer feedback records.",
        "total_feedback": total_feedback,
        "sentiment_breakdown": dict(sentiment_counts),
        "top_categories": top_categories,
        "recommendations": recommendations
    }



def generate_ai_response(question, product_insights):

    prompt = f"""
You are ProductOS AI, a concise product management assistant.

CUSTOMER DATA:
{product_insights}

QUESTION:
{question}

Provide:
1. Main finding
2. Evidence from the supplied data
3. Recommended action
4. One metric to monitor

Rules:
- Use only supplied data for factual claims.
- Do not invent metrics or customer complaints.
- Keep the answer under 150 words.
- Clearly label suggestions as recommendations.
"""

    try:
        response = requests.post(
            "http://127.0.0.1:11434/api/chat",
            json={
                "model": "llama3.2:3b",
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "stream": False,
                "options": {
                    "num_predict": 180,
                    "temperature": 0.3
                }
            },
            timeout=120
        )

        response.raise_for_status()

        result = response.json()
        return result["message"]["content"]

    except requests.exceptions.RequestException as error:
        raise RuntimeError(f"Ollama connection failed: {error}")

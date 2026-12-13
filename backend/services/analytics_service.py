
from collections import Counter


def build_dashboard_insights(feedback_records):

    total = len(feedback_records)

    if total == 0:
        return {
            "total_feedback": 0,
            "sentiment": {},
            "categories": {},
            "negative_themes": [],
            "product_problems": [],
            "recommendations": []
        }

    # 1. Sentiment analysis summary
    sentiment_counts = Counter(
        item["sentiment"] or "Unclassified"
        for item in feedback_records
    )

    sentiment_summary = {}

    for sentiment, count in sentiment_counts.items():
        sentiment_summary[sentiment] = {
            "count": count,
            "percentage": round((count / total) * 100, 2)
        }

    # 2. Category breakdown
    category_counts = Counter(
        item["category"] or "Other"
        for item in feedback_records
    )

    category_summary = {
        category: {
            "count": count,
            "percentage": round((count / total) * 100, 2)
        }
        for category, count in category_counts.items()
    }

    # 3. Identify negative feedback themes
    negative_records = [
        item for item in feedback_records
        if item["sentiment"] == "Negative"
    ]

    negative_themes = Counter(
        item["category"] or "Other"
        for item in negative_records
    )

    # 4. Generate potential product problems
    problem_descriptions = {
        "Performance": "Users are experiencing app performance issues.",
        "User Experience": "Users are facing usability or navigation difficulties.",
        "Content": "Users are reporting issues with learning content.",
        "Payments": "Users are experiencing payment-related difficulties.",
        "Customer Support": "Users are reporting customer support issues.",
        "Access": "Users are facing account or access difficulties.",
        "Other": "Some feedback needs further investigation."
    }

    product_problems = []

    for category, count in negative_themes.most_common():
        product_problems.append({
            "category": category,
            "negative_feedback_count": count,
            "problem": problem_descriptions.get(
                category,
                "Users are reporting an issue in this area."
            )
        })

    # 5. Suggest potential improvements
    improvement_suggestions = {
        "Performance": "Investigate crashes and improve app stability.",
        "User Experience": "Review navigation and simplify the user journey.",
        "Content": "Review course structure, assignments and learning material.",
        "Payments": "Investigate failed payments and refund delays.",
        "Customer Support": "Review support response times.",
        "Access": "Investigate login and document access issues.",
        "Other": "Collect more information to understand this feedback."
    }

    recommendations = [
        {
            "category": category,
            "suggestion": improvement_suggestions.get(
                category,
                "Investigate this feedback further."
            )
        }
        for category, count in negative_themes.most_common()
    ]

    return {
        "total_feedback": total,
        "sentiment": sentiment_summary,
        "categories": category_summary,
        "negative_themes": [
            {
                "category": category,
                "count": count
            }
            for category, count in negative_themes.most_common()
        ],
        "product_problems": product_problems,
        "recommendations": recommendations
    }

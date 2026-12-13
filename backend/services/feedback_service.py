
def analyze_sentiment(feedback_text, rating=None):
    """
    Classify feedback as Positive, Negative or Neutral.
    Uses rating first, then basic keyword matching.
    """

    if rating is not None:
        if rating <= 2:
            return "Negative"
        elif rating >= 4:
            return "Positive"
        else:
            return "Neutral"

    text = feedback_text.lower()

    negative_words = [
        "crash", "slow", "difficult", "failed",
        "cannot", "problem", "issue", "long",
        "poor", "error", "not working"
    ]

    positive_words = [
        "great", "good", "helpful", "easy",
        "excellent", "smooth", "clearly",
        "friendly", "love"
    ]

    negative_count = sum(word in text for word in negative_words)
    positive_count = sum(word in text for word in positive_words)

    if negative_count > positive_count:
        return "Negative"
    elif positive_count > negative_count:
        return "Positive"

    return "Neutral"


def categorize_feedback(feedback_text):
    """
    Assign a product category based on feedback keywords.
    """

    text = feedback_text.lower()

    categories = {
        "Performance": [
            "slow", "crash", "loading", "lag",
            "freezing", "performance"
        ],
        "User Experience": [
            "interface", "easy to use", "difficult",
            "navigation", "confusing", "user friendly"
        ],
        "Content": [
            "course", "video", "assignment",
            "learning", "training", "material"
        ],
        "Payments": [
            "payment", "transaction", "refund",
            "money", "deducted"
        ],
        "Customer Support": [
            "support", "response", "hr takes",
            "help", "customer service"
        ],
        "Access": [
            "login", "access", "password",
            "cannot access", "documents"
        ]
    }

    for category, keywords in categories.items():
        if any(keyword in text for keyword in keywords):
            return category

    return "Other"


def analyze_feedback(feedback_text, rating=None):
    """
    Run sentiment analysis and categorisation together.
    """

    return {
        "sentiment": analyze_sentiment(feedback_text, rating),
        "category": categorize_feedback(feedback_text)
    }


from collections import defaultdict


PROBLEM_DEFINITIONS = {
    "Performance": {
        "title": "Application Performance and Reliability",
        "problem": (
            "Users are experiencing application performance "
            "issues that may interrupt their learning journey."
        ),
        "opportunity": (
            "Investigate application crashes and improve "
            "course access reliability."
        )
    },

    "Content": {
        "title": "Learning Content and Assignment Experience",
        "problem": (
            "Users are reporting difficulties with learning "
            "content, assignments or educational material."
        ),
        "opportunity": (
            "Review course structure, assignment difficulty "
            "and availability of learning resources."
        )
    },

    "User Experience": {
        "title": "Learning Experience and Usability",
        "problem": (
            "Users are experiencing difficulties while "
            "consuming or navigating learning content."
        ),
        "opportunity": (
            "Investigate content navigation and improve "
            "the overall learning experience."
        )
    },

    "Access": {
        "title": "Account and Content Access",
        "problem": (
            "Users are experiencing difficulties accessing "
            "their accounts or learning resources."
        ),
        "opportunity": (
            "Investigate access barriers and simplify "
            "the account access journey."
        )
    },

    "Customer Support": {
        "title": "Customer Support Experience",
        "problem": (
            "Users are reporting difficulties obtaining "
            "timely assistance."
        ),
        "opportunity": (
            "Review support response times and improve "
            "customer assistance processes."
        )
    },

    "Payments": {
        "title": "Payment Experience",
        "problem": (
            "Users are reporting difficulties with "
            "payment or refund processes."
        ),
        "opportunity": (
            "Investigate payment failures and refund "
            "processing issues."
        )
    }
}


def discover_problems(feedback_records):

    grouped_feedback = defaultdict(list)

    # Consider negative feedback only
    for item in feedback_records:

        if item.sentiment != "Negative":
            continue

        category = item.category or "Other"

        grouped_feedback[category].append(item)

    problems = []

    for category, records in grouped_feedback.items():

        definition = PROBLEM_DEFINITIONS.get(category)

        if not definition:
            continue

        evidence = [
            {
                "feedback_id": item.id,
                "feedback_text": item.feedback_text,
                "rating": item.rating,
                "source": item.source
            }
            for item in records
        ]

        problems.append({
            "title": definition["title"],
            "category": category,
            "problem_statement": definition["problem"],
            "opportunity": definition["opportunity"],
            "negative_feedback_count": len(records),
            "evidence": evidence,
            "status": "Needs validation"
        })

    problems.sort(
        key=lambda problem: problem["negative_feedback_count"],
        reverse=True
    )

    return {
        "total_problems": len(problems),
        "problems": problems
    }

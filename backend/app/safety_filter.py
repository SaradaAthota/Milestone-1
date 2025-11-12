"""
Safety filter to detect advisory questions and provide safe refusals.
"""

# Keywords that indicate advisory questions
ADVISORY_KEYWORDS = [
    "should i",
    "should i buy",
    "should i sell",
    "should i invest",
    "is it good",
    "is it bad",
    "recommend",
    "suggestion",
    "advice",
    "what should",
    "which is better",
    "compare returns",
    "which fund",
    "best fund",
    "worst fund",
    "portfolio",
    "allocation",
    "how much to invest",
    "when to invest",
    "when to sell",
    "timing",
    "returns",
    "performance",
    "profit",
    "loss",
    "gain"
]

# Educational links for advisory questions
EDUCATIONAL_LINKS = {
    "default": "https://www.amfiindia.com/investor-corner/faqs",
    "sebi": "https://www.sebi.gov.in/sebiweb/home/HomeAction.do?doListing=yes&sid=1&ssid=3&smid=0",
    "amfi": "https://www.amfiindia.com/investor-corner/faqs"
}


def is_advisory_question(question: str) -> bool:
    """
    Check if a question is advisory in nature.
    
    Args:
        question: User's question
        
    Returns:
        True if question appears to be advisory, False otherwise
    """
    question_lower = question.lower().strip()
    
    # Check for advisory keywords
    for keyword in ADVISORY_KEYWORDS:
        if keyword in question_lower:
            return True
    
    # Check for question patterns that suggest advice
    advisory_patterns = [
        "should",
        "recommend",
        "advice",
        "better",
        "best",
        "worst",
        "compare",
        "returns",
        "performance"
    ]
    
    words = question_lower.split()
    advisory_word_count = sum(1 for word in words if any(pattern in word for pattern in advisory_patterns))
    
    # If multiple advisory keywords, likely advisory
    if advisory_word_count >= 2:
        return True
    
    return False


def get_safe_refusal_response(question: str, educational_link: str = None) -> dict:
    """
    Generate a safe refusal response for advisory questions.
    
    Args:
        question: User's question
        educational_link: Optional educational link
        
    Returns:
        Dictionary with refusal response
    """
    if not educational_link:
        educational_link = EDUCATIONAL_LINKS["default"]
    
    refusal_message = (
        "I can only provide factual information from verified sources. "
        "I cannot provide investment advice, recommendations, or comparisons. "
        f"For educational resources, please visit: {educational_link}"
    )
    
    return {
        "answer": refusal_message,
        "is_advisory": True,
        "educational_link": educational_link,
        "citation": {
            "url": educational_link,
            "title": "AMFI Investor FAQs",
            "section": "General Information",
            "last_updated": "Nov 2024"
        }
    }


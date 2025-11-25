# utils/ai_keywords.py

AI_KEYWORDS = [
    # General AI Words
    "ai", "artificial intelligence", "machine learning", "ml", "deep learning",
    "neural network", "neural-net", "neuralnet",
    "llm", "large language model", "language model",

    # Model Names
    "chatgpt", "gpt", "gpt-3", "gpt-4", "gpt-4o", "gpt4o",
    "claude", "anthropic", "bard", "gemini",
    "llama", "mistral", "mixtral",

    # Frameworks / Agents / Tools
    "autogpt", "babyagi", "langchain", "llamaindex",
    "agent", "agents", "ai agents", "multi-agent",
    "retrieval", "rag", "vector db", "vectordb", "embedding", "embeddings",

    # Buzzwords / Use-cases
    "gen ai", "generative ai", "genai",
    "prompt", "prompting", "prompt engineer", "prompt engineering",
    "copilot", "code interpreter", "assistants api",
]


def is_ai_post(text: str) -> bool:
    """
    Return True if the given text contains any AI-related keyword.
    """
    if not text:
        return False
    t = text.lower()
    return any(kw in t for kw in AI_KEYWORDS)

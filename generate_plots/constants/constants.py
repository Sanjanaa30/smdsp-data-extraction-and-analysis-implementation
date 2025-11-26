ATTRIBUTE_OF_TOXICITY = [
    "toxicity",
    "severe_toxicity",
    "identity_attack",
    "insult",
    "threat",
    "profanity",
    "sexually_explicit",
    "flirtation",
    "obscene",
    "spam",
    "unsubstantial",
]

# List of AI-related keywords to detect AI discussions.
# Used in strict filtering inside prepare_ai_posts_sample.py

AI_KEYWORDS = [
    # General AI terminology
    "ai",
    "artificial intelligence",
    "machine learning",
    "ml",
    "deep learning",
    "neural network",
    "neural-net",
    "neuralnet",
    "llm",
    "large language model",
    "language model",

    # AI model names
    "chatgpt",
    "gpt",
    "gpt-3",
    "gpt-4",
    "gpt-4o",
    "gpt4o",
    "claude",
    "anthropic",
    "bard",
    "gemini",
    "llama",
    "mistral",
    "mixtral",

    # AI agents, tools, frameworks
    "autogpt",
    "babyagi",
    "langchain",
    "llamaindex",
    "agent",
    "agents",
    "ai agents",
    "multi-agent",
    "retrieval",
    "rag",
    "vector db",
    "vectordb",
    "embedding",
    "embeddings",

    # GenAI + common buzzwords
    "gen ai",
    "generative ai",
    "genai",
    "prompt",
    "prompting",
    "prompt engineer",
    "prompt engineering",
    "copilot",
    "code interpreter",
    "assistants api",
]
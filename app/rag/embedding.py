def embed_text(text: str) -> set[str]:
    """Placeholder embedding boundary used by the local retriever.

    Production deployments can replace this with bge-large-zh or OpenAI
    embeddings and keep the retriever interface stable.
    """

    return {token for token in text.lower().split() if token}

def generate_summary(
    description: str,
    title: str,
    model: str,
    api_key: str | None = None,
) -> str | None:
    """Generate a 4-6 sentence book summary using LiteLLM.

    Returns None if litellm is not installed or the call fails.
    """
    try:
        import litellm
    except ImportError:
        return None

    # Set API key if provided (litellm also reads from env vars)
    if api_key:
        # litellm uses provider-specific env vars, but we can pass via api_key param
        pass

    prompt = (
        f"Based on the following description of the book \"{title}\", "
        f"write a concise summary in 4-6 sentences. Focus on what the book "
        f"is about and why someone might want to read it. "
        f"Return only the summary text, no preamble.\n\n"
        f"Description:\n{description}"
    )

    try:
        response = litellm.completion(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            api_key=api_key,
            max_tokens=300,
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return None

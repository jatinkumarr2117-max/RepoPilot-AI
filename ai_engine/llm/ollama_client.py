import ollama


class OllamaCodeClient:
    """Generates code suggestions using a local Ollama model."""

    def __init__(
        self,
        model: str = "qwen2.5-coder:7b",
        timeout: float = 120.0,
    ):
        self.model = model
        self.client = ollama.Client(
            timeout=timeout
        )

    def generate_fix(
        self,
        file_path: str,
        original_code: str,
        finding_title: str,
        finding_description: str,
        recommendation: str,
    ) -> str:

        prompt = f"""
You are an experienced software engineer.

Analyze the reported issue and generate a safe code correction.

File: {file_path}

Issue: {finding_title}

Description:
{finding_description}

Recommendation:
{recommendation}

Original code:
```python
{original_code}
```

Requirements:
1. Return only the replacement code.
2. Preserve the original code's indentation.
3. Do not include Markdown code fences.
4. Do not invent unavailable variables or functions.
5. Keep the correction focused on the reported issue.
6. If the issue cannot be safely fixed, return exactly:
UNABLE_TO_FIX
"""

        response = self.client.chat(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            options={
                "temperature": 0.1,
            },
        )

        generated_code = (
            response.message.content or ""
        ).strip()

        if not generated_code:
            raise ValueError(
                "The LLM returned an empty response."
            )

        if generated_code == "UNABLE_TO_FIX":
            raise ValueError(
                "The LLM could not generate a safe fix."
            )

        if generated_code.startswith("```"):
            lines = generated_code.splitlines()

            if lines and lines[0].startswith("```"):
                lines = lines[1:]

            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]

            generated_code = "\n".join(lines)

        if not generated_code.strip():
            raise ValueError(
                "The generated replacement code is empty."
            )

        return generated_code
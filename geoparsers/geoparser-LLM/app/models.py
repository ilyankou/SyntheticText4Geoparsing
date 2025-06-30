from pydantic import BaseModel
from typing import Any, Dict

class OllamaOptions(BaseModel):
    """Configuration options for Ollama model inference.
    Refer to the following source for more details:
    https://github.com/ollama/ollama/blob/main/docs/modelfile.md#valid-parameters-and-values """
    num_ctx: int = 2048
    repeat_last_n: int = 64
    repeat_penalty: float = 1.1
    temperature: float = 0.7
    seed: int = 0
    num_predict: int = -1
    top_k: int = 40
    top_p: float = 0.9
    min_p: float = 0.0


class OllamaKwargs(BaseModel):
    model: str = "llama3.2:latest"
    base_url: str = "http://host.docker.internal:11434"
    format: Any = ""
    stream: bool = False
    options: OllamaOptions = OllamaOptions()
    
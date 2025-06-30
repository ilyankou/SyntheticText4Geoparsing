import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
# When Ollama is running on localhost:11434 of the host system, we need to use the host.docker.internal address to debug inside the container.
HOST="http://host.docker.internal:11434"

from src.llm.providers.ollama_provider import OllamaProvider
import asyncio

def debug__init__():
    ollama_provider = OllamaProvider(host=HOST)

def debug_get_response():
    ollama_provider = OllamaProvider(host=HOST)
    prompts = [{"role": "system", "content": "Extract the Locations in the following format: '''LOCATION_NAME'''"}, {"role": "user", "content": "Where is Paris?"}]
    kwargs = {}
    txt_response, costs = asyncio.run(ollama_provider.get_response(prompts, kwargs=kwargs))
    print(txt_response, costs)

def debug__fetch_response():
    ollama_provider = OllamaProvider(host=HOST)
    prompts = [{"role": "user", "content": "Hello"}]
    kwargs = {}
    response = asyncio.run(ollama_provider._fetch_response(prompts, kwargs))
    print(response)

if __name__ == "__main__":
    # debug__init__()
    debug_get_response()
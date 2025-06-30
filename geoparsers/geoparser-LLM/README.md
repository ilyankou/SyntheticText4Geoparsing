# Requirements

To utilize LLMs you need access to a LLM provider. You can either get access through an API-Key (e.g. OpenAI, Gemini etc.) or you can setup Ollama locally or through Docker.

# Working on this Service

**The "app" Directory**

This directory contains the main code of the application, which means the endpoints.

**The "debug" Directory**

This directory contains python-scripts with functions implemented for debugging functions from the "app" or "src" directory.

**The "src" Directory**

This directory contains all functions/classes required for the endpoints of the application.

**The "tests" Directory**

This directory contains tests that should be run before committing a new feature to test that the application is still functioning.

# Setup Debugging of API in VSC

1.  Run the container from the "geoparser-LLM" directory.

If you do not have ollama running locally or use an API-Key you need to run the ollama container as well. **See the section "Starting the Service" for this.**

1. Attach VSC to the container through the container extension  
   ![Attach VSC to container](images/attach_vsc_container.png)

2. Check that the VSC Python extension is installed inside the container.
   ![Check VSC Python Extension in Container](images/check_vsc_python_extension.png)
3. Debug your code:

**If you want to debug the APP / API:**

- Add the following lines of code at the end of the main.py:

```python
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

- Run the main.py script in debug mode

- Set breakpoints etc.

- **Manually:** Call the endpoint of the application you want to debug under https://localhost:8000/docs

- **Automated:** Setup the debug_main_API.py script as follows and run it inside the container:

```python
import requests

PORT = 8000
BASE_URL = f"http://localhost:{PORT}"

def debug_heartbeat():
    response = requests.get(f"{BASE_URL}/heartbeat")
    print(response.status_code)
    assert response.status_code == 200

if __name__ == "__main__":
    debug_heartbeat()
```

**If you want to debug scripts:**

- Setup a debug_scriptname.py script as follows and run it inside the container in debug mode.

```python
import os
cwd = os.getcwd()
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.helper_functions import helper1

def debug_helper1():
    result = helper1()
    print(result)
    assert result == "This is helper function 1"

if __name__ == "__main__":
    debug_helper1()
```

# Start the service

## Starting and shutting down the service without ollama container

To start the service go to the "geoparser-LLM" directory. Then run the following command:

```sh
docker compose up -d
```

To shut down the service go to the "geoparser-LLM" directory. Then run the following command:

```sh
docker compose down
```

## Starting & shutting down the service with ollama container

**Nvidia GPU users**
To start the service go to the "geoparser-LLM" directory. Then run the following command:

```sh
docker compose --profile gpu-nvidia up -d
```

!Note!

If you have not used your Nvidia GPU with Docker before, please follow the [Ollama Docker instructions](https://github.com/ollama/ollama/blob/main/docs/docker.md).

To shut down the service go to the "geoparser-LLM" directory. Then run the following command:

```sh
docker compose --profile gpu-nvidia down
```

If you also want to remove the network that connects it to the geoparsing-container and the volume in which the LLMs are stored run:

```sh
docker compose --profile gpu-nvidia down --remove-orphans --volumes
```

**AMD GPU Users on Linux**
To start the service go to the "geoparser-LLM" directory. Then run the following command:

```sh
docker compose --profile gpu-amd up -d
```

To shut down the service go to the "geoparser-LLM" directory. Then run the following command:

```sh
docker compose --profile gpu-amd down
```

If you also want to remove the network that connects it to the geoparsing-container and the volume in which the LLMs are stored run:

```sh
docker compose --profile gpu-amd down --remove-orphans --volumes
```

**Mac Users running Ollama Locally**
If you’re using a Mac with an M1 or newer processor, you can't expose your GPU to the Docker instance, unfortunately. There are two options in this case:

Run the starter kit fully on CPU, like in the section "For everyone else" below
Run Ollama on your Mac for faster inference, and connect to that from the n8n instance
If you want to run Ollama on your mac, check the Ollama homepage for installation instructions, and run the starter kit as follows:

To start the service go to the "geoparser-LLM" directory. Then run the following command:

```sh
docker compose up -d
```

To shut down the service go to the "geoparser-LLM" directory. Then run the following command:

```sh
docker compose down
```

If you also want to remove the network and any volumes attached to the service run:

```sh
docker compose down --remove-orphans --volumes
```

**Everyone Else**
For Mac Users with a sillicon chip M1 or newer it is recommended to install ollama locally to improve inference.

To start the service go to the "geoparser-LLM" directory. Then run the following command:

```sh
docker compose --profile cpu up -d
```

To shut down the service go to the "geoparser-LLM" directory. Then run the following command:

```sh
docker compose --profile cpu down
```

If you also want to remove the network that connects it to the geoparsing-container and the volume in which the LLMs are stored run:

```sh
docker compose --profile cpu down --remove-orphans --volumes
```

# Testing the Service

Before you commit the updated code you should check that all tests are working. To run the tests do the following steps:

1.  Run the container from the "geoparser-LLM" directory.

If you do not have ollama running locally or use an API-Key you need to run the ollama container as well. **See the section "Starting the Service" for this.**

1. Attach VSC to the container through the container extension  
   ![Attach VSC to container](images/attach_vsc_container.png)

2. Check that the VSC Python extension is installed inside the container.
   ![Check VSC Python Extension in Container](images/check_vsc_python_extension.png)
3. Debug your code:

**If you want to test the APP / API:**

- Add the following lines of code at the end of the main.py:

```python
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

- Run the main.py script in debug mode

- Run the test_api.py script

```python
import requests

PORT = 8000
BASE_URL = f"http://localhost:{PORT}"

def test_heartbeat():
    response = requests.get(f"{BASE_URL}/heartbeat")
    print(response.status_code)
    assert response.status_code == 200

if __name__ == "__main__":
    test_heartbeat()
```

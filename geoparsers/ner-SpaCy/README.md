# Requirements

- Docker & Docker Compose installed

- Optionally: Visual Studio Code as IDE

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

1.  Run the container

```sh
docker compose up -d
```

1. Attach VSC to the container through the container extension & open the folder "src"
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

To start the service go to the "geoparser-irchel" directory. Then run the following command:

```sh
docker compose up -d
```

# Shut down the service

To shut down the service go to the "geoparser-irchel" directory. Then run the following command:

```sh
docker compose down
```

# Access the FastAPI

You can access the geoparser-service now under https://localhost:12000/docs

# Installing different SpaCy NER Models

1. You can adjust the requirements.txt file to download the required spacy-model when the container is created.

2. You can download the wanted SpaCy model by running the following command inside the container. However in this case the model is not part of the image and therefore lost once the container is deleted:

```bash
python -m spacy download MODELNAME
```

# Additional Information

https://docs.geoparser.app/en/latest/installation.html

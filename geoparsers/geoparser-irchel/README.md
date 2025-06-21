# Setup Debugging VSC

1. Create a virtual environment, activate it and install requests

```sh
python -m venv venv

source venv/bin/activate

pip install requests
pip install dotenv
```

2. Setup visual studio code debug configuration

- Create a ".vscode" folder in the main directory of your project
- Adjust the launch.json file to your environment if needed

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

# Debug the service

If you have properly configured your launch.json file you should be able to run the debug configuration in the debug window of VSC.

# Additional Information

https://docs.geoparser.app/en/latest/installation.html

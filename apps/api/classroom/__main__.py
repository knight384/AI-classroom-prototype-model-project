import logging

import uvicorn

from classroom.config import Settings
from classroom.http.main import app

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    uvicorn.run(app, host="127.0.0.1", port=Settings().backend_port, access_log=False)

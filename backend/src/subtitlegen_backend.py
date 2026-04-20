from __future__ import annotations

import uvicorn

from subtitlegen.main import app, config


if __name__ == "__main__":
    uvicorn.run(app, host=config.host, port=config.port, reload=False)


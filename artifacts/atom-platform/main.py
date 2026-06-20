import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from fastapi.responses import RedirectResponse
from atom_platform.api.server import app

@app.get("/", include_in_schema=False)
async def root_redirect():
    return RedirectResponse(url="/ui")

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 3000))
    uvicorn.run(app, host="0.0.0.0", port=port, reload=False)

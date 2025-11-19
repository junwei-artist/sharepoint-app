"""
File server - HTTP server using FastAPI
"""
import os
import logging
import uvicorn
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from jinja2 import Template, FileSystemLoader, Environment
from app.routes import router
from app.config_loader import get_config
from lib.resource_path import resource_path
import json


# Configure logging
def setup_logging():
    """Setup logging configuration"""
    config = get_config()
    log_config = config.get("logging", {})
    
    log_file = log_config.get("file", "logs/server.log")
    log_level = log_config.get("level", "INFO")
    max_bytes = log_config.get("max_bytes", 10485760)
    backup_count = log_config.get("backup_count", 5)
    
    # Ensure log directory exists
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler for startup and shutdown"""
    logger = logging.getLogger(__name__)
    
    # Startup
    logger.info("Starting SharePoint server...")
    config = get_config()
    logger.info(f"Root folder: {config.root_folder}")
    logger.info(f"Server: {config.server_host}:{config.server_port}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down SharePoint server...")


def create_app() -> FastAPI:
    """Create and configure FastAPI application"""
    config = get_config()
    
    app = FastAPI(
        title=config.get("server.title", "SharePoint Local API"),
        version=config.get("server.version", "1.0.0"),
        lifespan=lifespan
    )
    
    # CORS middleware
    cors_origins = config.get("security.cors_origins", ["*"])
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH", "HEAD"],
        allow_headers=["*"],
        max_age=600,
    )
    
    # Setup static files and templates
    # Use resource_path to handle both dev and bundled paths
    static_dir = resource_path("app/web/static")
    templates_dir = resource_path("app/web/templates")
    
    # Mount static files
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    
    # Setup templates
    jinja_env = None
    if templates_dir.exists():
        loader = FileSystemLoader(str(templates_dir))
        jinja_env = Environment(loader=loader, autoescape=True)
    
    # Include API routers
    app.include_router(router)
    
    # WebSocket connection manager
    class ConnectionManager:
        def __init__(self):
            self.active_connections: dict = {}
        
        async def connect(self, websocket: WebSocket, upload_id: str):
            await websocket.accept()
            self.active_connections[upload_id] = websocket
        
        def disconnect(self, upload_id: str):
            if upload_id in self.active_connections:
                del self.active_connections[upload_id]
        
        async def send_progress(self, upload_id: str, data: dict):
            if upload_id in self.active_connections:
                try:
                    await self.active_connections[upload_id].send_json(data)
                except Exception:
                    self.disconnect(upload_id)
    
    manager = ConnectionManager()
    
    @app.websocket("/ws/upload/{upload_id}")
    async def websocket_endpoint(websocket: WebSocket, upload_id: str):
        """WebSocket endpoint for upload progress"""
        await manager.connect(websocket, upload_id)
        try:
            while True:
                # Keep connection alive and handle any messages
                await websocket.receive_text()
        except WebSocketDisconnect:
            manager.disconnect(upload_id)
    
    # Store manager in app state for routes to access
    app.state.upload_manager = manager
    
    # Serve web pages
    @app.get("/", response_class=HTMLResponse)
    async def root(request: Request):
        """Serve the main web interface"""
        if jinja_env:
            template = jinja_env.get_template("index.html")
            return HTMLResponse(template.render(request=request))
        else:
            # Fallback if templates not found
            return HTMLResponse("""
            <!DOCTYPE html>
            <html>
            <head><title>SharePoint API</title></head>
            <body>
                <h1>SharePoint Local API</h1>
                <p>Version: {}</p>
                <p>API available at <a href="/api/health">/api/health</a></p>
            </body>
            </html>
            """.format(config.get("server.version", "1.0.0")))
    
    @app.get("/api", response_class=HTMLResponse)
    async def api_info(request: Request):
        """API info page"""
        return HTMLResponse("""
        <!DOCTYPE html>
        <html>
        <head><title>SharePoint API</title></head>
        <body>
            <h1>SharePoint Local API</h1>
            <p>Version: {}</p>
            <h2>Available Endpoints:</h2>
            <ul>
                <li><a href="/api/health">GET /api/health</a> - Health check</li>
                <li><a href="/api/files">GET /api/files</a> - List files</li>
                <li>POST /api/files/upload - Upload file</li>
                <li>GET /api/files/download - Download file</li>
                <li>POST /api/files/mkdir - Create directory</li>
                <li>DELETE /api/files/delete - Delete file/directory</li>
            </ul>
            <p><a href="/">← Back to File Browser</a></p>
        </body>
        </html>
        """.format(config.get("server.version", "1.0.0")))
    
    return app


def run_server(host: str = None, port: int = None):
    """Run the server"""
    setup_logging()
    config = get_config()
    
    host = host or config.server_host
    port = port or config.server_port
    
    app = create_app()
    
    logger = logging.getLogger(__name__)
    logger.info(f"Starting server on {host}:{port}")
    
    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    run_server()


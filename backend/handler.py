"""
AWS Lambda Handler for Velvet Rose API
Uses Mangum to wrap FastAPI for Lambda compatibility
"""

from mangum import Mangum
from main import app

handler = Mangum(app, lifespan="off")

"""
Database configuration and connection management
"""
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging

logger = logging.getLogger(__name__)

# Global database client and database instances
client = None
database = None


async def connect_to_mongo():
    """Create database connection"""
    global client, database
    try:
        mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
        db_name = os.environ.get('DB_NAME', 'biopolyml')
        
        client = AsyncIOMotorClient(mongo_url)
        database = client[db_name]
        
        # Test the connection
        await database.command("ping")
        logger.info(f"Successfully connected to MongoDB: {db_name}")
        
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {str(e)}")
        raise


async def close_mongo_connection():
    """Close database connection"""
    global client
    if client:
        client.close()
        logger.info("Closed MongoDB connection")


async def get_database():
    """Get database instance for dependency injection"""
    global database
    if database is None:
        await connect_to_mongo()
    return database
import redis
import os
from app.services.agentic_assistant import ask_assistant

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=6379,
    decode_responses=True
)

def connection_check():
    return redis_client.ping()
#result=connection_check()
#print(result)

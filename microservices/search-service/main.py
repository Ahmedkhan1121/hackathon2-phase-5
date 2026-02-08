"""
Search Service for Todo Application
Handles advanced search and indexing
"""
import asyncio
from typing import Dict, List, Optional
from datetime import datetime
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from sqlmodel import SQLModel, Field, create_engine, Session, select
import uvicorn
from elasticsearch import Elasticsearch
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Elasticsearch configuration
ES_HOST = "elasticsearch:9200"
es_client = Elasticsearch([ES_HOST])

# Initialize Elasticsearch index
def init_elasticsearch_index():
    """Initialize the Elasticsearch index for tasks"""
    index_settings = {
        "settings": {
            "number_of_shards": 1,
            "number_of_replicas": 0
        },
        "mappings": {
            "properties": {
                "title": {"type": "text", "analyzer": "standard"},
                "description": {"type": "text", "analyzer": "standard"},
                "priority": {"type": "keyword"},
                "status": {"type": "keyword"},
                "due_date": {"type": "date"},
                "labels": {"type": "keyword"},
                "user_id": {"type": "keyword"},
                "created_at": {"type": "date"}
            }
        }
    }

    if not es_client.indices.exists(index="todo_tasks"):
        es_client.indices.create(index="todo_tasks", body=index_settings)
        logger.info("Created Elasticsearch index for tasks")

class SearchRequest(BaseModel):
    query: str
    filters: Optional[Dict] = None
    sort_by: Optional[str] = "created_at"
    sort_order: Optional[str] = "desc"
    page: int = 1
    size: int = 20

class SearchResponse(BaseModel):
    hits: List[Dict]
    total: int
    took: int

app = FastAPI(title="Todo Search Service")

@app.on_event("startup")
async def startup_event():
    """Initialize Elasticsearch index on startup"""
    init_elasticsearch_index()

@app.post("/api/search", response_model=SearchResponse)
async def search_tasks(request: SearchRequest):
    """Advanced search for tasks"""
    try:
        # Build Elasticsearch query
        query_body = {
            "query": {
                "bool": {
                    "should": [
                        {
                            "multi_match": {
                                "query": request.query,
                                "fields": ["title^2", "description"],
                                "type": "best_fields",
                                "fuzziness": "AUTO"
                            }
                        }
                    ],
                    "filter": []
                }
            },
            "from": (request.page - 1) * request.size,
            "size": request.size,
            "sort": [
                {request.sort_by: {"order": request.sort_order}}
            ]
        }

        # Add filters
        if request.filters:
            for field, value in request.filters.items():
                if isinstance(value, list):
                    query_body["query"]["bool"]["filter"].append({
                        "terms": {field: value}
                    })
                else:
                    query_body["query"]["bool"]["filter"].append({
                        "term": {field: value}
                    })

        # Execute search
        response = es_client.search(index="todo_tasks", body=query_body)

        return SearchResponse(
            hits=[hit["_source"] for hit in response["hits"]["hits"]],
            total=response["hits"]["total"]["value"],
            took=response["took"]
        )
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/suggest")
async def suggest_completions(query: str = Query(..., min_length=1)):
    """Get search suggestions/completions"""
    try:
        suggest_body = {
            "suggest": {
                "task_suggestions": {
                    "prefix": query,
                    "completion": {
                        "field": "title_completion"
                    }
                }
            }
        }

        # Note: This assumes a completion field was set up in the index
        # In practice, you might want to use a different approach
        # like using ngram analyzers or fuzzy matching

        # For now, return a mock response
        return {
            "suggestions": [
                f"{query} task",
                f"{query} important task",
                f"{query} urgent task"
            ]
        }
    except Exception as e:
        logger.error(f"Suggestions error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/index/{task_id}")
async def index_task(task_id: str, task_data: Dict):
    """Index a single task in Elasticsearch"""
    try:
        # Add completion field for suggestions
        task_data["title_completion"] = {
            "input": [task_data.get("title", ""), task_data.get("description", "")],
            "weight": 1
        }

        result = es_client.index(index="todo_tasks", id=task_id, body=task_data)
        return {"result": result["result"], "id": task_id}
    except Exception as e:
        logger.error(f"Indexing error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/index/{task_id}")
async def delete_task_from_index(task_id: str):
    """Remove a task from Elasticsearch index"""
    try:
        result = es_client.delete(index="todo_tasks", id=task_id, ignore=[404])
        return {"result": result["result"], "id": task_id}
    except Exception as e:
        logger.error(f"Deletion error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        if es_client.ping():
            return {"status": "healthy", "elasticsearch": "connected"}
        else:
            return {"status": "unhealthy", "elasticsearch": "disconnected"}
    except Exception:
        return {"status": "unhealthy", "elasticsearch": "error"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8002)
# app/core/performance.py
"""
Performance optimization features for domain reseller application.
Includes caching, background job processing, and performance monitoring.
"""

import time
import hashlib
import pickle
import json
import logging
import threading
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable, Union
from dataclasses import dataclass, asdict
from enum import Enum
from functools import wraps
import weakref
from collections import defaultdict, OrderedDict
import queue
import concurrent.futures

try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False

try:
    import celery
    CELERY_AVAILABLE = True
except ImportError:
    CELERY_AVAILABLE = False

class CacheLevel(Enum):
    """Cache levels for different data types."""
    MEMORY = "memory"
    REDIS = "redis"
    DATABASE = "database"

class JobPriority(Enum):
    """Job priority levels."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4

@dataclass
class CacheEntry:
    """Cache entry with metadata."""
    key: str
    value: Any
    created_at: datetime
    expires_at: Optional[datetime]
    access_count: int
    last_accessed: datetime
    size_bytes: int
    
    def is_expired(self) -> bool:
        """Check if cache entry is expired."""
        if self.expires_at is None:
            return False
        return datetime.utcnow() > self.expires_at
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'key': self.key,
            'created_at': self.created_at.isoformat(),
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'access_count': self.access_count,
            'last_accessed': self.last_accessed.isoformat(),
            'size_bytes': self.size_bytes
        }

@dataclass
class BackgroundJob:
    """Background job definition."""
    id: str
    name: str
    function: Callable
    args: tuple
    kwargs: dict
    priority: JobPriority
    created_at: datetime
    scheduled_at: Optional[datetime]
    max_retries: int
    retry_count: int
    timeout_seconds: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'priority': self.priority.value,
            'created_at': self.created_at.isoformat(),
            'scheduled_at': self.scheduled_at.isoformat() if self.scheduled_at else None,
            'max_retries': self.max_retries,
            'retry_count': self.retry_count,
            'timeout_seconds': self.timeout_seconds
        }

class MemoryCache:
    """High-performance in-memory cache with LRU eviction."""
    
    def __init__(self, max_size: int = 1000, max_memory_mb: int = 100):
        self.max_size = max_size
        self.max_memory_bytes = max_memory_mb * 1024 * 1024
        self.cache: OrderedDict[str, CacheEntry] = OrderedDict()
        self.current_memory_bytes = 0
        self.lock = threading.RLock()
        self.stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0,
            'memory_evictions': 0
        }
        
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        with self.lock:
            if key not in self.cache:
                self.stats['misses'] += 1
                return None
            
            entry = self.cache[key]
            
            # Check expiration
            if entry.is_expired():
                self._remove_entry(key)
                self.stats['misses'] += 1
                return None
            
            # Update access statistics
            entry.access_count += 1
            entry.last_accessed = datetime.utcnow()
            
            # Move to end (most recently used)
            self.cache.move_to_end(key)
            
            self.stats['hits'] += 1
            return entry.value
    
    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> bool:
        """Set value in cache."""
        with self.lock:
            # Calculate size
            try:
                size_bytes = len(pickle.dumps(value))
            except Exception:
                size_bytes = 1024  # Fallback estimate
            
            # Check if value is too large
            if size_bytes > self.max_memory_bytes:
                return False
            
            # Calculate expiration
            expires_at = None
            if ttl_seconds:
                expires_at = datetime.utcnow() + timedelta(seconds=ttl_seconds)
            
            # Remove existing entry if present
            if key in self.cache:
                self._remove_entry(key)
            
            # Create new entry
            entry = CacheEntry(
                key=key,
                value=value,
                created_at=datetime.utcnow(),
                expires_at=expires_at,
                access_count=0,
                last_accessed=datetime.utcnow(),
                size_bytes=size_bytes
            )
            
            # Ensure we have space
            self._ensure_space(size_bytes)
            
            # Add entry
            self.cache[key] = entry
            self.current_memory_bytes += size_bytes
            
            return True
    
    def delete(self, key: str) -> bool:
        """Delete value from cache."""
        with self.lock:
            if key in self.cache:
                self._remove_entry(key)
                return True
            return False
    
    def clear(self):
        """Clear all cache entries."""
        with self.lock:
            self.cache.clear()
            self.current_memory_bytes = 0
    
    def _remove_entry(self, key: str):
        """Remove entry and update memory usage."""
        if key in self.cache:
            entry = self.cache[key]
            self.current_memory_bytes -= entry.size_bytes
            del self.cache[key]
    
    def _ensure_space(self, required_bytes: int):
        """Ensure sufficient space by evicting entries."""
        # Evict by size first
        while (self.current_memory_bytes + required_bytes > self.max_memory_bytes and 
               len(self.cache) > 0):
            # Remove least recently used
            oldest_key = next(iter(self.cache))
            self._remove_entry(oldest_key)
            self.stats['memory_evictions'] += 1
        
        # Evict by count
        while len(self.cache) >= self.max_size:
            oldest_key = next(iter(self.cache))
            self._remove_entry(oldest_key)
            self.stats['evictions'] += 1
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        with self.lock:
            total_requests = self.stats['hits'] + self.stats['misses']
            hit_rate = (self.stats['hits'] / total_requests * 100) if total_requests > 0 else 0
            
            return {
                'entries': len(self.cache),
                'memory_usage_mb': self.current_memory_bytes / (1024 * 1024),
                'memory_usage_percent': (self.current_memory_bytes / self.max_memory_bytes * 100),
                'hit_rate_percent': hit_rate,
                'total_hits': self.stats['hits'],
                'total_misses': self.stats['misses'],
                'total_evictions': self.stats['evictions'],
                'memory_evictions': self.stats['memory_evictions']
            }

class RedisCache:
    """Redis-based distributed cache."""
    
    def __init__(self, redis_client=None, key_prefix: str = "dr_cache:"):
        self.redis_client = redis_client
        self.key_prefix = key_prefix
        self.logger = logging.getLogger('performance.redis_cache')
        
    def _get_key(self, key: str) -> str:
        """Get prefixed cache key."""
        return f"{self.key_prefix}{key}"
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from Redis cache."""
        if not self.redis_client:
            return None
        
        try:
            redis_key = self._get_key(key)
            data = self.redis_client.get(redis_key)
            
            if data is None:
                return None
            
            # Deserialize
            return pickle.loads(data)
            
        except Exception as e:
            self.logger.error(f"Redis cache get error for key {key}: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> bool:
        """Set value in Redis cache."""
        if not self.redis_client:
            return False
        
        try:
            redis_key = self._get_key(key)
            data = pickle.dumps(value)
            
            if ttl_seconds:
                self.redis_client.setex(redis_key, ttl_seconds, data)
            else:
                self.redis_client.set(redis_key, data)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Redis cache set error for key {key}: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """Delete value from Redis cache."""
        if not self.redis_client:
            return False
        
        try:
            redis_key = self._get_key(key)
            return bool(self.redis_client.delete(redis_key))
            
        except Exception as e:
            self.logger.error(f"Redis cache delete error for key {key}: {e}")
            return False
    
    def clear_pattern(self, pattern: str) -> int:
        """Clear keys matching pattern."""
        if not self.redis_client:
            return 0
        
        try:
            redis_pattern = self._get_key(pattern)
            keys = self.redis_client.keys(redis_pattern)
            
            if keys:
                return self.redis_client.delete(*keys)
            
            return 0
            
        except Exception as e:
            self.logger.error(f"Redis cache clear pattern error for {pattern}: {e}")
            return 0

class CacheManager:
    """Multi-level cache manager."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        
        # Initialize memory cache
        memory_config = self.config.get('memory_cache', {})
        self.memory_cache = MemoryCache(
            max_size=memory_config.get('max_size', 1000),
            max_memory_mb=memory_config.get('max_memory_mb', 100)
        )
        
        # Initialize Redis cache
        self.redis_cache = None
        if REDIS_AVAILABLE and self.config.get('redis_cache', {}).get('enabled', False):
            redis_config = self.config.get('redis_cache', {})
            try:
                redis_client = redis.Redis(
                    host=redis_config.get('host', 'localhost'),
                    port=redis_config.get('port', 6379),
                    db=redis_config.get('db', 1),
                    decode_responses=False  # We need binary for pickle
                )
                self.redis_cache = RedisCache(redis_client)
            except Exception as e:
                logging.getLogger('performance.cache').error(f"Failed to initialize Redis cache: {e}")
        
        self.logger = logging.getLogger('performance.cache')
    
    def get(self, key: str, level: CacheLevel = CacheLevel.MEMORY) -> Optional[Any]:
        """Get value from cache with fallback."""
        # Try memory cache first
        value = self.memory_cache.get(key)
        if value is not None:
            return value
        
        # Try Redis cache if available and requested
        if level in [CacheLevel.REDIS] and self.redis_cache:
            value = self.redis_cache.get(key)
            if value is not None:
                # Store in memory cache for faster access
                self.memory_cache.set(key, value, ttl_seconds=300)  # 5 minutes
                return value
        
        return None
    
    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None, 
            level: CacheLevel = CacheLevel.MEMORY) -> bool:
        """Set value in cache."""
        success = True
        
        # Always store in memory cache
        if not self.memory_cache.set(key, value, ttl_seconds):
            success = False
        
        # Store in Redis if requested and available
        if level in [CacheLevel.REDIS] and self.redis_cache:
            if not self.redis_cache.set(key, value, ttl_seconds):
                success = False
        
        return success
    
    def delete(self, key: str) -> bool:
        """Delete from all cache levels."""
        memory_success = self.memory_cache.delete(key)
        redis_success = True
        
        if self.redis_cache:
            redis_success = self.redis_cache.delete(key)
        
        return memory_success or redis_success
    
    def clear(self, pattern: str = None):
        """Clear cache entries."""
        self.memory_cache.clear()
        
        if self.redis_cache and pattern:
            self.redis_cache.clear_pattern(pattern)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        stats = {
            'memory_cache': self.memory_cache.get_stats(),
            'redis_cache_available': self.redis_cache is not None
        }
        
        return stats

class BackgroundJobProcessor:
    """Background job processing system."""
    
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers
        self.job_queue = queue.PriorityQueue()
        self.executor = concurrent.futures.ThreadPoolExecutor(max_workers=max_workers)
        self.running_jobs: Dict[str, concurrent.futures.Future] = {}
        self.completed_jobs: Dict[str, Dict[str, Any]] = {}
        self.failed_jobs: Dict[str, Dict[str, Any]] = {}
        self.is_running = False
        self.logger = logging.getLogger('performance.jobs')
        
    def start(self):
        """Start job processor."""
        if self.is_running:
            return
        
        self.is_running = True
        self._start_job_processor()
        self.logger.info(f"Background job processor started with {self.max_workers} workers")
    
    def stop(self):
        """Stop job processor."""
        self.is_running = False
        self.executor.shutdown(wait=True)
        self.logger.info("Background job processor stopped")
    
    def submit_job(self, job: BackgroundJob) -> str:
        """Submit a job for background processing."""
        # Add to queue with priority (lower number = higher priority)
        priority_value = 5 - job.priority.value  # Invert for queue ordering
        self.job_queue.put((priority_value, job.created_at, job))
        
        self.logger.info(f"Job submitted: {job.name} (ID: {job.id}, Priority: {job.priority.value})")
        return job.id
    
    def _start_job_processor(self):
        """Start background thread to process jobs."""
        def process_jobs():
            while self.is_running:
                try:
                    # Get job from queue (blocks for up to 1 second)
                    try:
                        priority, created_at, job = self.job_queue.get(timeout=1)
                    except queue.Empty:
                        continue
                    
                    # Check if job should be executed now
                    if job.scheduled_at and datetime.utcnow() < job.scheduled_at:
                        # Re-queue for later
                        self.job_queue.put((priority, created_at, job))
                        time.sleep(1)
                        continue
                    
                    # Submit job to executor
                    future = self.executor.submit(self._execute_job, job)
                    self.running_jobs[job.id] = future
                    
                    # Set up completion callback
                    future.add_done_callback(lambda f, job_id=job.id: self._job_completed(job_id, f))
                    
                except Exception as e:
                    self.logger.error(f"Error in job processor: {e}")
        
        thread = threading.Thread(target=process_jobs, daemon=True)
        thread.start()
    
    def _execute_job(self, job: BackgroundJob) -> Any:
        """Execute a background job."""
        start_time = time.time()
        
        try:
            self.logger.info(f"Executing job: {job.name} (ID: {job.id})")
            
            # Execute with timeout
            result = job.function(*job.args, **job.kwargs)
            
            execution_time = time.time() - start_time
            self.logger.info(f"Job completed: {job.name} (ID: {job.id}) in {execution_time:.2f}s")
            
            return {
                'success': True,
                'result': result,
                'execution_time': execution_time,
                'completed_at': datetime.utcnow()
            }
            
        except Exception as e:
            execution_time = time.time() - start_time
            self.logger.error(f"Job failed: {job.name} (ID: {job.id}) - {e}")
            
            return {
                'success': False,
                'error': str(e),
                'execution_time': execution_time,
                'failed_at': datetime.utcnow()
            }
    
    def _job_completed(self, job_id: str, future: concurrent.futures.Future):
        """Handle job completion."""
        try:
            result = future.result()
            
            if result['success']:
                self.completed_jobs[job_id] = result
            else:
                self.failed_jobs[job_id] = result
            
            # Remove from running jobs
            if job_id in self.running_jobs:
                del self.running_jobs[job_id]
                
        except Exception as e:
            self.logger.error(f"Error handling job completion for {job_id}: {e}")
    
    def get_job_status(self, job_id: str) -> Dict[str, Any]:
        """Get status of a job."""
        if job_id in self.running_jobs:
            return {'status': 'running', 'job_id': job_id}
        elif job_id in self.completed_jobs:
            return {'status': 'completed', 'job_id': job_id, **self.completed_jobs[job_id]}
        elif job_id in self.failed_jobs:
            return {'status': 'failed', 'job_id': job_id, **self.failed_jobs[job_id]}
        else:
            return {'status': 'not_found', 'job_id': job_id}
    
    def get_stats(self) -> Dict[str, Any]:
        """Get job processor statistics."""
        return {
            'running_jobs': len(self.running_jobs),
            'completed_jobs': len(self.completed_jobs),
            'failed_jobs': len(self.failed_jobs),
            'queue_size': self.job_queue.qsize(),
            'max_workers': self.max_workers,
            'is_running': self.is_running
        }

def cache_result(key_func: Callable = None, ttl_seconds: int = 300, 
                level: CacheLevel = CacheLevel.MEMORY):
    """Decorator to cache function results."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Get cache manager from global or create one
            cache_manager = getattr(wrapper, '_cache_manager', None)
            if cache_manager is None:
                cache_manager = CacheManager()
                wrapper._cache_manager = cache_manager
            
            # Generate cache key
            if key_func:
                cache_key = key_func(*args, **kwargs)
            else:
                # Default key generation
                key_parts = [func.__name__]
                key_parts.extend(str(arg) for arg in args)
                key_parts.extend(f"{k}={v}" for k, v in sorted(kwargs.items()))
                cache_key = hashlib.md5("|".join(key_parts).encode()).hexdigest()
            
            # Try to get from cache
            cached_result = cache_manager.get(cache_key, level)
            if cached_result is not None:
                return cached_result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            cache_manager.set(cache_key, result, ttl_seconds, level)
            
            return result
        
        return wrapper
    return decorator

def background_job(priority: JobPriority = JobPriority.NORMAL, 
                  max_retries: int = 3, timeout_seconds: int = 300):
    """Decorator to make function a background job."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Get job processor from global or create one
            job_processor = getattr(wrapper, '_job_processor', None)
            if job_processor is None:
                job_processor = BackgroundJobProcessor()
                job_processor.start()
                wrapper._job_processor = job_processor
            
            # Create job
            job = BackgroundJob(
                id=str(time.time()) + "_" + func.__name__,
                name=func.__name__,
                function=func,
                args=args,
                kwargs=kwargs,
                priority=priority,
                created_at=datetime.utcnow(),
                scheduled_at=None,
                max_retries=max_retries,
                retry_count=0,
                timeout_seconds=timeout_seconds
            )
            
            # Submit job
            return job_processor.submit_job(job)
        
        return wrapper
    return decorator

# Global instances
cache_manager = CacheManager()
job_processor = BackgroundJobProcessor()

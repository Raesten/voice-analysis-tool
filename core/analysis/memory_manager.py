"""
Memory Management Utilities

This module provides utilities for efficient memory management in the voice analysis tool,
particularly for handling large audio arrays and matplotlib figures.
"""

import gc
import psutil
import os
import numpy as np
import matplotlib.pyplot as plt
from typing import Dict, Any, Optional, List, Callable
from contextlib import contextmanager
import weakref
import time


class MemoryManager:
    """
    Centralized memory management for the voice analysis application.
    
    This class provides utilities for monitoring memory usage, cleaning up resources,
    and preventing memory leaks in long-running applications.
    """
    
    def __init__(self, max_memory_mb: Optional[int] = None, 
                 cleanup_threshold: float = 0.8):
        """
        Initialize the memory manager.
        
        Args:
            max_memory_mb: Maximum memory usage in MB before cleanup
            cleanup_threshold: Memory usage threshold (0.0-1.0) to trigger cleanup
        """
        self.max_memory_mb = max_memory_mb
        self.cleanup_threshold = cleanup_threshold
        self.cleanup_callbacks: List[Callable] = []
        self.memory_history: List[Dict[str, Any]] = []
        self.figure_refs: List[weakref.ref] = []
        self.array_refs: List[weakref.ref] = []
        
    def register_cleanup_callback(self, callback: Callable):
        """Register a callback to be called during memory cleanup."""
        self.cleanup_callbacks.append(callback)
    
    def get_memory_usage(self) -> Dict[str, Any]:
        """
        Get current memory usage information.
        
        Returns:
            Dictionary containing memory usage statistics
        """
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        system_memory = psutil.virtual_memory()
        
        return {
            'process_rss_mb': memory_info.rss / (1024 * 1024),
            'process_vms_mb': memory_info.vms / (1024 * 1024),
            'system_total_mb': system_memory.total / (1024 * 1024),
            'system_available_mb': system_memory.available / (1024 * 1024),
            'system_used_percent': system_memory.percent,
            'timestamp': time.time()
        }
    
    def log_memory_usage(self, label: str = ""):
        """Log current memory usage with optional label."""
        usage = self.get_memory_usage()
        usage['label'] = label
        self.memory_history.append(usage)
        
        # Keep only last 100 entries
        if len(self.memory_history) > 100:
            self.memory_history = self.memory_history[-100:]
    
    def should_cleanup(self) -> bool:
        """Check if memory cleanup should be performed."""
        usage = self.get_memory_usage()
        
        # Check system memory threshold
        if usage['system_used_percent'] > (self.cleanup_threshold * 100):
            return True
        
        # Check process memory limit
        if (self.max_memory_mb and 
            usage['process_rss_mb'] > self.max_memory_mb):
            return True
        
        return False
    
    def cleanup_memory(self, force: bool = False):
        """
        Perform memory cleanup operations.
        
        Args:
            force: If True, perform cleanup regardless of thresholds
        """
        if not force and not self.should_cleanup():
            return
        
        initial_usage = self.get_memory_usage()
        
        # Close matplotlib figures
        self._cleanup_figures()
        
        # Clean up numpy arrays
        self._cleanup_arrays()
        
        # Run registered cleanup callbacks
        for callback in self.cleanup_callbacks:
            try:
                callback()
            except Exception as e:
                print(f"Cleanup callback error: {e}")
        
        # Force garbage collection
        collected = gc.collect()
        
        final_usage = self.get_memory_usage()
        
        print(f"Memory cleanup completed:")
        print(f"  Figures closed: {len(self.figure_refs)}")
        print(f"  Arrays cleaned: {len(self.array_refs)}")
        print(f"  Garbage collected: {collected} objects")
        print(f"  Memory freed: {initial_usage['process_rss_mb'] - final_usage['process_rss_mb']:.1f} MB")
        
        # Clear references
        self.figure_refs.clear()
        self.array_refs.clear()
    
    def _cleanup_figures(self):
        """Clean up matplotlib figures."""
        # Close all figures
        plt.close('all')
        
        # Clear figure references
        self.figure_refs = [ref for ref in self.figure_refs if ref() is not None]
    
    def _cleanup_arrays(self):
        """Clean up large numpy arrays."""
        # Clear array references
        self.array_refs = [ref for ref in self.array_refs if ref() is not None]
    
    def track_figure(self, figure):
        """Track a matplotlib figure for cleanup."""
        self.figure_refs.append(weakref.ref(figure))
    
    def track_array(self, array: np.ndarray):
        """Track a large numpy array for cleanup."""
        if array.nbytes > 1024 * 1024:  # Only track arrays > 1MB
            self.array_refs.append(weakref.ref(array))
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get comprehensive memory statistics."""
        current = self.get_memory_usage()
        
        if not self.memory_history:
            return current
        
        # Calculate statistics from history
        rss_values = [entry['process_rss_mb'] for entry in self.memory_history]
        vms_values = [entry['process_vms_mb'] for entry in self.memory_history]
        
        stats = {
            'current': current,
            'history_length': len(self.memory_history),
            'rss_stats': {
                'min': min(rss_values),
                'max': max(rss_values),
                'mean': np.mean(rss_values),
                'std': np.std(rss_values)
            },
            'vms_stats': {
                'min': min(vms_values),
                'max': max(vms_values),
                'mean': np.mean(vms_values),
                'std': np.std(vms_values)
            },
            'tracked_figures': len(self.figure_refs),
            'tracked_arrays': len(self.array_refs)
        }
        
        return stats
    
    def monitor_memory(self, interval: float = 5.0, duration: float = 60.0):
        """
        Monitor memory usage for a specified duration.
        
        Args:
            interval: Monitoring interval in seconds
            duration: Total monitoring duration in seconds
        """
        start_time = time.time()
        
        while time.time() - start_time < duration:
            self.log_memory_usage(f"monitor_{time.time()}")
            
            if self.should_cleanup():
                print("Memory threshold exceeded, performing cleanup...")
                self.cleanup_memory()
            
            time.sleep(interval)
    
    def reset_history(self):
        """Reset memory usage history."""
        self.memory_history.clear()


class ArrayManager:
    """
    Manager for large numpy arrays to prevent memory bloat.
    """
    
    def __init__(self, max_arrays: int = 10, max_size_mb: int = 100):
        """
        Initialize array manager.
        
        Args:
            max_arrays: Maximum number of arrays to keep in memory
            max_size_mb: Maximum total size of arrays in MB
        """
        self.max_arrays = max_arrays
        self.max_size_mb = max_size_mb
        self.arrays: List[Dict[str, Any]] = []
        self.total_size_mb = 0
    
    def add_array(self, name: str, array: np.ndarray, 
                  priority: int = 0) -> bool:
        """
        Add an array to the manager.
        
        Args:
            name: Name identifier for the array
            array: Numpy array to manage
            priority: Priority for keeping the array (higher = more important)
            
        Returns:
            True if array was added, False if rejected due to size limits
        """
        size_mb = array.nbytes / (1024 * 1024)
        
        # Check if adding this array would exceed limits
        if (len(self.arrays) >= self.max_arrays or 
            self.total_size_mb + size_mb > self.max_size_mb):
            
            # Try to remove low-priority arrays
            if not self._make_space(priority, size_mb):
                return False
        
        # Add the array
        self.arrays.append({
            'name': name,
            'array': array,
            'size_mb': size_mb,
            'priority': priority,
            'timestamp': time.time()
        })
        
        self.total_size_mb += size_mb
        return True
    
    def get_array(self, name: str) -> Optional[np.ndarray]:
        """Get an array by name."""
        for array_info in self.arrays:
            if array_info['name'] == name:
                return array_info['array']
        return None
    
    def remove_array(self, name: str) -> bool:
        """Remove an array by name."""
        for i, array_info in enumerate(self.arrays):
            if array_info['name'] == name:
                self.total_size_mb -= array_info['size_mb']
                del self.arrays[i]
                return True
        return False
    
    def _make_space(self, required_priority: int, required_size_mb: float) -> bool:
        """Try to make space by removing low-priority arrays."""
        # Sort by priority (ascending) and timestamp (ascending)
        self.arrays.sort(key=lambda x: (x['priority'], x['timestamp']))
        
        removed_size = 0
        to_remove = []
        
        for i, array_info in enumerate(self.arrays):
            if (array_info['priority'] < required_priority and 
                removed_size < required_size_mb):
                removed_size += array_info['size_mb']
                to_remove.append(i)
        
        # Remove arrays (in reverse order to maintain indices)
        for i in reversed(to_remove):
            self.total_size_mb -= self.arrays[i]['size_mb']
            del self.arrays[i]
        
        return removed_size >= required_size_mb
    
    def cleanup_old_arrays(self, max_age_seconds: float = 300):
        """Remove arrays older than specified age."""
        current_time = time.time()
        to_remove = []
        
        for i, array_info in enumerate(self.arrays):
            if current_time - array_info['timestamp'] > max_age_seconds:
                to_remove.append(i)
        
        # Remove arrays (in reverse order)
        for i in reversed(to_remove):
            self.total_size_mb -= self.arrays[i]['size_mb']
            del self.arrays[i]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get array manager statistics."""
        return {
            'total_arrays': len(self.arrays),
            'total_size_mb': self.total_size_mb,
            'max_arrays': self.max_arrays,
            'max_size_mb': self.max_size_mb,
            'utilization': len(self.arrays) / self.max_arrays,
            'size_utilization': self.total_size_mb / self.max_size_mb
        }


@contextmanager
def memory_cleanup_context(manager: MemoryManager):
    """
    Context manager for automatic memory cleanup.
    
    Usage:
        with memory_cleanup_context(memory_manager):
            # Do memory-intensive operations
            pass
        # Memory cleanup happens automatically
    """
    initial_usage = manager.get_memory_usage()
    
    try:
        yield manager
    finally:
        # Check if cleanup is needed
        current_usage = manager.get_memory_usage()
        if (current_usage['process_rss_mb'] > initial_usage['process_rss_mb'] * 1.2):
            manager.cleanup_memory()


def create_optimized_array(array: np.ndarray, 
                          dtype: Optional[np.dtype] = None) -> np.ndarray:
    """
    Create a memory-optimized copy of an array.
    
    Args:
        array: Input array
        dtype: Optional data type for optimization
        
    Returns:
        Optimized array copy
    """
    if dtype is None:
        # Use float32 for audio data to save memory
        if array.dtype == np.float64:
            dtype = np.float32
        else:
            dtype = array.dtype
    
    if array.dtype != dtype:
        return array.astype(dtype)
    else:
        return array.copy()


def downsample_for_display(array: np.ndarray, max_points: int = 10000) -> np.ndarray:
    """
    Downsample an array for display purposes to save memory.
    
    Args:
        array: Input array
        max_points: Maximum number of points to keep
        
    Returns:
        Downsampled array
    """
    if len(array) <= max_points:
        return array
    
    # Calculate downsampling factor
    factor = len(array) // max_points
    
    # Downsample
    downsampled = array[::factor]
    
    return downsampled


# Global memory manager instance
_global_memory_manager = MemoryManager()


def get_global_memory_manager() -> MemoryManager:
    """Get the global memory manager instance."""
    return _global_memory_manager


def cleanup_global_memory():
    """Clean up global memory."""
    _global_memory_manager.cleanup_memory(force=True)

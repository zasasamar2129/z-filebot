import time
import asyncio
from typing import Callable
from pyrogram.types import Message

class ProgressTracker:
    def __init__(self, message: Message, operation: str = "Processing"):
        self.message = message
        self.operation = operation
        self.start_time = time.time()
        self.last_update = 0
        self.update_interval = 2  # seconds
    
    async def update(self, current: int, total: int, stage: str = ""):
        """Update progress message"""
        current_time = time.time()
        
        # Throttle updates to avoid rate limiting
        if current_time - self.last_update < self.update_interval and current != total:
            return
        
        self.last_update = current_time
        
        try:
            percentage = (current / total) * 100 if total > 0 else 0
            elapsed = time.time() - self.start_time
            
            # Calculate ETA
            if current > 0 and elapsed > 0:
                speed = current / elapsed
                eta = (total - current) / speed if speed > 0 else 0
                eta_str = f"ETA: {self._format_time(eta)}"
            else:
                eta_str = "Calculating..."
            
            progress_bar = self._create_progress_bar(percentage)
            stage_info = f"\n📝 **Stage:** {stage}" if stage else ""
            
            text = (
                f"🔄 **{self.operation}**\n"
                f"{progress_bar} {percentage:.1f}%\n"
                f"📊 **Progress:** {self._format_size(current)} / {self._format_size(total)}\n"
                f"⏱️ **Elapsed:** {self._format_time(elapsed)} | {eta_str}"
                f"{stage_info}"
            )
            
            await self.message.edit_text(text)
            
        except Exception as e:
            # Silently handle message edit errors (like same content)
            pass
    
    def _create_progress_bar(self, percentage: float, length: int = 20) -> str:
        """Create a visual progress bar"""
        filled = int(length * percentage / 100)
        empty = length - filled
        return "█" * filled + "░" * empty
    
    def _format_size(self, size_bytes: int) -> str:
        """Format size in human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
    
    def _format_time(self, seconds: float) -> str:
        """Format time in human-readable format"""
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            return f"{int(seconds // 60)}m {int(seconds % 60)}s"
        else:
            return f"{int(seconds // 3600)}h {int((seconds % 3600) // 60)}m"

async def track_progress(current, total, progress_tracker: ProgressTracker, stage: str = ""):
    """Wrapper function for progress tracking"""
    await progress_tracker.update(current, total, stage)
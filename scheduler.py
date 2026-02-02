"""
Scheduler for automated LinkedIn posting
Uses APScheduler for time-based job execution
"""
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import logging
from typing import Optional, Callable
import pytz

logger = logging.getLogger(__name__)


class LinkedInPostScheduler:
    """Schedule and manage automated LinkedIn posts"""
    
    def __init__(self, timezone: str = "America/Phoenix"):
        """
        Initialize scheduler
        
        Args:
            timezone: Timezone for scheduling (default: America/Phoenix for Tucson)
        """
        self.scheduler = AsyncIOScheduler(timezone=pytz.timezone(timezone))
        self.timezone = timezone
        self.jobs = {}
        
    def add_daily_post_job(
        self,
        job_func: Callable,
        hour: int,
        minute: int = 0,
        job_id: str = "daily_linkedin_post"
    ):
        """
        Add a daily posting job
        
        Args:
            job_func: Async function to call for posting
            hour: Hour to post (0-23)
            minute: Minute to post (0-59)
            job_id: Unique identifier for the job
        """
        # Create cron trigger for daily execution
        trigger = CronTrigger(
            hour=hour,
            minute=minute,
            timezone=self.timezone
        )
        
        # Add job to scheduler
        job = self.scheduler.add_job(
            job_func,
            trigger=trigger,
            id=job_id,
            replace_existing=True,
            misfire_grace_time=3600  # Allow 1 hour grace period
        )
        
        self.jobs[job_id] = job
        
        logger.info(
            f"Scheduled daily post at {hour:02d}:{minute:02d} {self.timezone} "
            f"(Job ID: {job_id})"
        )
        
        return job
        
    def add_interval_post_job(
        self,
        job_func: Callable,
        hours: int = 0,
        minutes: int = 0,
        job_id: str = "interval_linkedin_post"
    ):
        """
        Add an interval-based posting job
        
        Args:
            job_func: Async function to call for posting
            hours: Interval in hours
            minutes: Interval in minutes
            job_id: Unique identifier for the job
        """
        job = self.scheduler.add_job(
            job_func,
            trigger='interval',
            hours=hours,
            minutes=minutes,
            id=job_id,
            replace_existing=True
        )
        
        self.jobs[job_id] = job
        
        logger.info(
            f"Scheduled interval post every {hours}h {minutes}m (Job ID: {job_id})"
        )
        
        return job
        
    def remove_job(self, job_id: str):
        """Remove a scheduled job"""
        try:
            self.scheduler.remove_job(job_id)
            if job_id in self.jobs:
                del self.jobs[job_id]
            logger.info(f"Removed job: {job_id}")
        except Exception as e:
            logger.error(f"Failed to remove job {job_id}: {e}")
            
    def start(self):
        """Start the scheduler"""
        if not self.scheduler.running:
            self.scheduler.start()
            logger.info("Scheduler started")
            
            # Log all scheduled jobs
            jobs = self.scheduler.get_jobs()
            if jobs:
                logger.info(f"Active jobs: {len(jobs)}")
                for job in jobs:
                    logger.info(f"  - {job.id}: {job.next_run_time}")
            else:
                logger.warning("No jobs scheduled")
        else:
            logger.warning("Scheduler is already running")
            
    def stop(self):
        """Stop the scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Scheduler stopped")
            
    def get_next_run_time(self, job_id: str) -> Optional[datetime]:
        """Get the next scheduled run time for a job"""
        job = self.jobs.get(job_id)
        if job:
            return job.next_run_time
        return None
        
    def list_jobs(self):
        """List all scheduled jobs"""
        jobs = self.scheduler.get_jobs()
        job_info = []
        for job in jobs:
            job_info.append({
                "id": job.id,
                "next_run": job.next_run_time,
                "trigger": str(job.trigger)
            })
        return job_info


# Example usage
async def example_post_function():
    """Example post function to be scheduled"""
    logger.info(f"Executing scheduled post at {datetime.now()}")
    # This is where you'd call your content generator and MCP client
    await asyncio.sleep(1)
    logger.info("Post completed!")


async def main():
    """Example usage of scheduler"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create scheduler
    scheduler = LinkedInPostScheduler(timezone="America/Phoenix")
    
    # Schedule daily post at 9:00 AM
    scheduler.add_daily_post_job(
        job_func=example_post_function,
        hour=9,
        minute=0
    )
    
    # Start scheduler
    scheduler.start()
    
    # List scheduled jobs
    jobs = scheduler.list_jobs()
    print("\nScheduled Jobs:")
    for job in jobs:
        print(f"  {job['id']}: Next run at {job['next_run']}")
    
    # Keep the script running
    try:
        while True:
            await asyncio.sleep(60)
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        scheduler.stop()


if __name__ == "__main__":
    asyncio.run(main())

from apscheduler.schedulers.asyncio import AsyncIOScheduler  # type: ignore
from loguru import logger

scheduler = AsyncIOScheduler(timezone="Europe/Moscow")


async def setup_scheduler() -> None:  # NOSONAR
    # scheduler.add_job(
    #     func=,
    #     kwargs={},
    #     trigger='cron',
    #     day=1
    # )
    if any(scheduler.get_jobs()):
        scheduler.start()
        logger.info("Scheduler started")
    else:
        logger.warning("Scheduler not started")

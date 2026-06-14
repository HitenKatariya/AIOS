import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

scheduler = AsyncIOScheduler()


class WorkflowJob:
    def __init__(
        self,
        name: str,
        user_id: str,
        workflow_type: str,
        trigger_config: dict[str, Any],
        params: Optional[dict[str, Any]] = None,
    ):
        self.id = str(uuid.uuid4())
        self.name = name
        self.user_id = user_id
        self.workflow_type = workflow_type
        self.trigger_config = trigger_config
        self.params = params or {}
        self.created_at = datetime.now(timezone.utc).isoformat()
        self.last_run: Optional[str] = None
        self.next_run: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "user_id": self.user_id,
            "workflow_type": self.workflow_type,
            "trigger_config": self.trigger_config,
            "params": self.params,
            "created_at": self.created_at,
            "last_run": self.last_run,
            "next_run": self.next_run,
        }


class WorkflowScheduler:
    def __init__(self):
        self.jobs: dict[str, WorkflowJob] = {}
        self._started = False

    def start(self):
        if not self._started:
            scheduler.start()
            self._started = True

    def stop(self):
        if self._started:
            scheduler.shutdown(wait=False)
            self._started = False

    def add_cron_job(
        self,
        name: str,
        user_id: str,
        workflow_type: str,
        cron_expr: str,
        params: Optional[dict[str, Any]] = None,
        func=None,
    ) -> WorkflowJob:
        job = WorkflowJob(name, user_id, workflow_type, {"type": "cron", "expression": cron_expr}, params)
        self.jobs[job.id] = job

        trigger = CronTrigger.from_crontab(cron_expr)
        scheduler.add_job(
            func or self._default_handler,
            trigger=trigger,
            id=job.id,
            args=[job.id],
            replace_existing=True,
        )
        job.next_run = scheduler.get_job(job.id).next_run_time.isoformat() if scheduler.get_job(job.id) else None
        return job

    def add_interval_job(
        self,
        name: str,
        user_id: str,
        workflow_type: str,
        hours: int = 0,
        minutes: int = 0,
        params: Optional[dict[str, Any]] = None,
        func=None,
    ) -> WorkflowJob:
        job = WorkflowJob(
            name, user_id, workflow_type,
            {"type": "interval", "hours": hours, "minutes": minutes},
            params,
        )
        self.jobs[job.id] = job

        trigger = IntervalTrigger(hours=hours, minutes=minutes)
        scheduler.add_job(
            func or self._default_handler,
            trigger=trigger,
            id=job.id,
            args=[job.id],
            replace_existing=True,
        )
        job.next_run = scheduler.get_job(job.id).next_run_time.isoformat() if scheduler.get_job(job.id) else None
        return job

    async def _default_handler(self, job_id: str):
        job = self.jobs.get(job_id)
        if job:
            job.last_run = datetime.now(timezone.utc).isoformat()
            aps_job = scheduler.get_job(job_id)
            job.next_run = aps_job.next_run_time.isoformat() if aps_job else None

    def remove_job(self, job_id: str):
        self.jobs.pop(job_id, None)
        scheduler.remove_job(job_id)

    def get_jobs(self, user_id: Optional[str] = None) -> list[dict[str, Any]]:
        if user_id:
            return [j.to_dict() for j in self.jobs.values() if j.user_id == user_id]
        return [j.to_dict() for j in self.jobs.values()]


workflow_scheduler = WorkflowScheduler()

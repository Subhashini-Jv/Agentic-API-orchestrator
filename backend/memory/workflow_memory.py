from __future__ import annotations

import hashlib
import json
import re
import uuid
from datetime import datetime, timezone

from sqlalchemy import (create_engine, Column, DateTime, Integer, String, Text,
                          select)
from sqlalchemy.orm import (DeclarativeBase, Mapped, Session, mapped_column,
                          sessionmaker)

from config import Settings
from schemas.workflow import HistoricalExecution


class Base(DeclarativeBase):
    pass


class WorkflowTemplate(Base):
    __tablename__ = "workflow_templates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    prompt: Mapped[str] = mapped_column(String(500), nullable=False)
    prompt_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    plan_json: Mapped[str] = mapped_column(Text, nullable=False)
    success_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_used_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class WorkflowExecution(Base):
    __tablename__ = "workflow_executions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    prompt: Mapped[str] = mapped_column(String(500), nullable=False)
    summary: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    plan_json: Mapped[str] = mapped_column(Text, nullable=False)
    results_json: Mapped[str] = mapped_column(Text, nullable=False)
    reasoning_json: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class WorkflowMemory(Base):
    __tablename__ = "workflow_memory"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    prompt: Mapped[str] = mapped_column(String(500), nullable=False)
    workflow: Mapped[str] = mapped_column(String(500), nullable=False)

    def __init__(self, settings: Settings) -> None:
        connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
        self.engine = create_engine(settings.database_url, future=True, connect_args=connect_args)
        self.session_factory = sessionmaker(bind=self.engine, expire_on_commit=False, future=True)

    def init_db(self) -> None:
        Base.metadata.create_all(self.engine)

    def save_workflow(self, prompt: str, plan: dict, succeeded: bool) -> None:
        normalized = self._normalize(prompt)
        prompt_hash = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
        now = datetime.now(timezone.utc)
        with self.session_factory() as session:
            template = session.scalar(
                select(WorkflowTemplate).where(WorkflowTemplate.prompt_hash == prompt_hash)
            )
            if template is None:
                template = WorkflowTemplate(
                    prompt=prompt,
                    prompt_hash=prompt_hash,
                    plan_json=json.dumps(plan),
                    success_count=1 if succeeded else 0,
                    last_used_at=now,
                )
                session.add(template)
            else:
                template.prompt = prompt
                template.plan_json = json.dumps(plan)
                template.last_used_at = now
                if succeeded:
                    template.success_count += 1
            session.commit()

    def find_similar(self, prompt: str) -> dict | None:
        normalized = self._normalize(prompt)
        exact_hash = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
        with self.session_factory() as session:
            exact = session.scalar(select(WorkflowTemplate).where(WorkflowTemplate.prompt_hash == exact_hash))
            if exact is not None:
                return {
                    "prompt": exact.prompt,
                    "plan": json.loads(exact.plan_json),
                    "similarity": 1.0,
                    "success_count": exact.success_count,
                }

            templates = session.scalars(
                select(WorkflowTemplate).order_by(WorkflowTemplate.last_used_at.desc()).limit(25)
            ).all()

        scored: list[tuple[float, WorkflowTemplate]] = []
        prompt_tokens = set(self._tokenize(prompt))
        for template in templates:
            candidate_tokens = set(self._tokenize(template.prompt))
            if not candidate_tokens:
                continue
            score = len(prompt_tokens & candidate_tokens) / len(prompt_tokens | candidate_tokens)
            scored.append((score, template))

        if not scored:
            return None

        similarity, best = max(scored, key=lambda item: item[0])
        if similarity < 0.35:
            return None
        return {
            "prompt": best.prompt,
            "plan": json.loads(best.plan_json),
            "similarity": similarity,
            "success_count": best.success_count,
        }

    def save_execution(
        self,
        prompt: str,
        summary: str,
        plan: dict,
        results: list[dict],
        reasoning: list[dict],
        status: str,
        created_at: datetime,
    ) -> str:
        execution_id = str(uuid.uuid4())
        with self.session_factory() as session:
            session.add(
                WorkflowExecution(
                    id=execution_id,
                    prompt=prompt,
                    summary=summary,
                    status=status,
                    plan_json=json.dumps(plan),
                    results_json=json.dumps(results),
                    reasoning_json=json.dumps(reasoning),
                    created_at=created_at,
                )
            )
            session.commit()
        return execution_id

    def list_executions(self, limit: int = 20) -> list[HistoricalExecution]:
        with self.session_factory() as session:
            rows = session.scalars(
                select(WorkflowExecution)
                .order_by(WorkflowExecution.created_at.desc())
                .limit(limit)
            ).all()

        return [
            HistoricalExecution(
                execution_id=row.id,
                prompt=row.prompt,
                status=row.status,
                created_at=(
                    row.created_at.replace(tzinfo=timezone.utc)
                    if row.created_at.tzinfo is None
                    else row.created_at
                ),
                summary=row.summary,
            )
            for row in rows
        ]

    def _normalize(self, prompt: str) -> str:
        return " ".join(self._tokenize(prompt))

    def _tokenize(self, prompt: str) -> list[str]:
        return re.findall(r"[a-z0-9]+", prompt.lower())

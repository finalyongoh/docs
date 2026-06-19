# AgentHub Analysis MVP Integration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the on-demand repository analysis flow where Java Backend triggers Python AgentTrace asynchronously using gitingest for snapshot-aligned source code scans, and receives the final completed/failed analysis results via a callback URL.

**Architecture:** Java Backend manages DB state and initiates analysis, while Python AgentTrace runs the pipeline asynchronously to completion. Communication is purely REST API based, with local concurrency locks, full run-through on uncertainty, and callback updates to the backend.

**Tech Stack:** Java 21, Spring Boot, Spring Data JPA, Flyway, Python 3.12, FastAPI, LangGraph, PostgreSQL.

---

## File Structure

### Java Backend (`agenthub-backend`)
*   Create: `src/main/resources/db/migration/V2__add_repository_analyses.sql` (DB schema migration)
*   Create: `src/main/java/com/yongoh/agenthub_backend/repository/model/RepositoryAnalysis.java` (JPA Entity)
*   Create: `src/main/java/com/yongoh/agenthub_backend/repository/repository/RepositoryAnalysisRepository.java` (JPA Repository)
*   Create: `src/main/java/com/yongoh/agenthub_backend/repository/service/AnalysisService.java` (Orchestrates requests & callback updates)
*   Create: `src/main/java/com/yongoh/agenthub_backend/repository/controller/AnalysisController.java` (Exposes Callback endpoint for Python)
*   Create: `src/main/java/com/yongoh/agenthub_backend/repository/client/AgentTraceClient.java` (HTTP client to trigger Python)

### Python AgentTrace (`agenttrace`)
*   Modify: `src/agenttrace/config.py` (Add AGENTS_CALLBACK_URL environment variable configuration)
*   Create: `src/agenttrace/api/analysis.py` (FastAPI router for triggering analysis)
*   Modify: `src/agenttrace/main.py` (Include routers)
*   Modify: `src/agenttrace/agents/analysis/nodes/collect_snapshot.py` (Integrate commit-aligned gitingest fetch)
*   Modify: `src/agenttrace/agents/analysis/nodes/persist_analysis.py` (Send result JSON callback to Backend instead of local file overwrite)

---

## Tasks

### Task 1: DB Schema & Model setup (Java)

**Files:**
*   Create: `src/main/resources/db/migration/V2__add_repository_analyses.sql`
*   Create: `src/main/java/com/yongoh/agenthub_backend/repository/model/RepositoryAnalysis.java`
*   Create: `src/main/java/com/yongoh/agenthub_backend/repository/repository/RepositoryAnalysisRepository.java`

- [ ] **Step 1: Write migration SQL script**
  Create the DDL mapping inside `src/main/resources/db/migration/V2__add_repository_analyses.sql`:
  ```sql
  CREATE TABLE repository_analyses (
      analysis_id       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      repository_id     UUID NOT NULL,
      snapshot_id       UUID NOT NULL,
      status            VARCHAR(40) NOT NULL DEFAULT 'QUEUED',
      result_json       JSONB,
      error_message     TEXT,
      created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
      updated_at        TIMESTAMPTZ NOT NULL DEFAULT now()
  );
  CREATE INDEX idx_analyses_repo_completed ON repository_analyses (repository_id, status);
  CREATE INDEX idx_analyses_status ON repository_analyses (status);
  ```

- [ ] **Step 2: Create RepositoryAnalysis Entity**
  Write entity structure in `src/main/java/com/yongoh/agenthub_backend/repository/model/RepositoryAnalysis.java`:
  ```java
  package com.yongoh.agenthub_backend.repository.model;

  import jakarta.persistence.*;
  import lombok.*;
  import java.util.UUID;
  import java.time.OffsetDateTime;

  @Entity
  @Table(name = "repository_analyses")
  @Getter
  @Setter
  @NoArgsConstructor
  @AllArgsConstructor
  @Builder
  public class RepositoryAnalysis {
      @Id
      @GeneratedValue(strategy = GenerationType.UUID)
      private UUID analysisId;

      private UUID repositoryId;
      private UUID snapshotId;

      @Column(nullable = false)
      private String status;

      @Column(columnDefinition = "jsonb")
      private String resultJson;

      private String errorMessage;

      private OffsetDateTime createdAt;
      private OffsetDateTime updatedAt;

      @PrePersist
      protected void onCreate() {
          createdAt = OffsetDateTime.now();
          updatedAt = OffsetDateTime.now();
      }

      @PreUpdate
      protected void onUpdate() {
          updatedAt = OffsetDateTime.now();
      }
  }
  ```

- [ ] **Step 3: Create JPA Repository**
  Create `src/main/java/com/yongoh/agenthub_backend/repository/repository/RepositoryAnalysisRepository.java`:
  ```java
  package com.yongoh.agenthub_backend.repository.repository;

  import com.yongoh.agenthub_backend.repository.model.RepositoryAnalysis;
  import org.springframework.data.jpa.repository.JpaRepository;
  import java.util.UUID;

  public interface RepositoryAnalysisRepository extends JpaRepository<RepositoryAnalysis, UUID> {
  }
  ```

- [ ] **Step 4: Commit**
  Run: `git add .`
  Commit: `git commit -m "feat(backend): add repository_analyses table schema and JPA models"`

---

### Task 2: Backend Orchestration & Callback (Java)

**Files:**
*   Create: `src/main/java/com/yongoh/agenthub_backend/repository/service/AnalysisService.java`
*   Create: `src/main/java/com/yongoh/agenthub_backend/repository/controller/AnalysisController.java`
*   Create: `src/main/java/com/yongoh/agenthub_backend/repository/client/AgentTraceClient.java`
*   Create: `src/test/java/com/yongoh/agenthub_backend/repository/service/AnalysisServiceTest.java`

- [ ] **Step 1: Create HTTP Client for AgentTrace**
  Implement `AgentTraceClient` in `src/main/java/com/yongoh/agenthub_backend/repository/client/AgentTraceClient.java`:
  ```java
  package com.yongoh.agenthub_backend.repository.client;

  import org.springframework.web.client.RestClient;
  import org.springframework.stereotype.Component;
  import lombok.RequiredArgsConstructor;
  import java.util.Map;
  import java.util.UUID;

  @Component
  @RequiredArgsConstructor
  public class AgentTraceClient {
      private final RestClient restClient = RestClient.builder().baseUrl("http://localhost:8000").build();

      public void triggerAnalysis(UUID analysisId, UUID repositoryId, UUID snapshotId, String commitSha, String githubUrl) {
          restClient.post()
              .uri("/api/v1/analysis")
              .body(Map.of(
                  "analysis_id", analysisId.toString(),
                  "repository_id", repositoryId.toString(),
                  "snapshot_id", snapshotId.toString(),
                  "commit_sha", commitSha,
                  "github_url", githubUrl
              ))
              .retrieve()
              .toBodilessEntity();
      }
  }
  ```

- [ ] **Step 2: Create AnalysisService**
  Implement `AnalysisService` in `src/main/java/com/yongoh/agenthub_backend/repository/service/AnalysisService.java`:
  ```java
  package com.yongoh.agenthub_backend.repository.service;

  import com.yongoh.agenthub_backend.repository.model.RepositoryAnalysis;
  import com.yongoh.agenthub_backend.repository.repository.RepositoryAnalysisRepository;
  import com.yongoh.agenthub_backend.repository.client.AgentTraceClient;
  import org.springframework.stereotype.Service;
  import org.springframework.transaction.annotation.Transactional;
  import lombok.RequiredArgsConstructor;
  import java.util.UUID;

  @Service
  @RequiredArgsConstructor
  public class AnalysisService {
      private final RepositoryAnalysisRepository repository;
      private final AgentTraceClient client;

      @Transactional
      public RepositoryAnalysis requestAnalysis(UUID repositoryId, UUID snapshotId, String commitSha, String githubUrl) {
          RepositoryAnalysis analysis = RepositoryAnalysis.builder()
              .repositoryId(repositoryId)
              .snapshotId(snapshotId)
              .status("QUEUED")
              .build();
          
          RepositoryAnalysis saved = repository.save(analysis);
          client.triggerAnalysis(saved.getAnalysisId(), repositoryId, snapshotId, commitSha, githubUrl);
          return saved;
      }

      @Transactional
      public void updateStatus(UUID analysisId, String status, String resultJson, String errorMessage) {
          RepositoryAnalysis analysis = repository.findById(analysisId)
              .orElseThrow(() -> new IllegalArgumentException("Analysis not found: " + analysisId));
          analysis.setStatus(status);
          if (resultJson != null) analysis.setResultJson(resultJson);
          if (errorMessage != null) analysis.setErrorMessage(errorMessage);
          repository.save(analysis);
      }
  }
  ```

- [ ] **Step 3: Create Controller for Callback**
  Create `src/main/java/com/yongoh/agenthub_backend/repository/controller/AnalysisController.java`:
  ```java
  package com.yongoh.agenthub_backend.repository.controller;

  import com.yongoh.agenthub_backend.repository.service.AnalysisService;
  import org.springframework.web.bind.annotation.*;
  import org.springframework.http.ResponseEntity;
  import lombok.RequiredArgsConstructor;
  import lombok.Data;
  import java.util.UUID;

  @RestController
  @RequestMapping("/api/v1/internal/analysis")
  @RequiredArgsConstructor
  public class AnalysisController {
      private final AnalysisService service;

      @PostMapping("/callback")
      public ResponseEntity<Void> callback(@RequestBody CallbackRequest request) {
          service.updateStatus(request.getAnalysisId(), request.getStatus(), request.getResultJson(), request.getErrorMessage());
          return ResponseEntity.ok().build();
      }

      @Data
      public static class CallbackRequest {
          private UUID analysisId;
          private String status;
          private String resultJson;
          private String errorMessage;
      }
  }
  ```

- [ ] **Step 4: Write integration test**
  Add unit tests in `src/test/java/com/yongoh/agenthub_backend/repository/service/AnalysisServiceTest.java` validating DB lifecycle changes.
  Run: `./gradlew test`
  Expected: All tests pass.

- [ ] **Step 5: Commit**
  Run: `git add .`
  Commit: `git commit -m "feat(backend): implement on-demand analysis triggers and callback receiver"`

---

### Task 3: AgentTrace API Routing & Config (Python)

**Files:**
*   Modify: `src/agenttrace/config.py`
*   Create: `src/agenttrace/api/analysis.py`
*   Modify: `src/agenttrace/main.py`
*   Create: `tests/test_api_analysis.py`

- [ ] **Step 1: Modify Config for Callback URL**
  Modify `src/agenttrace/config.py` to support `AGENTS_CALLBACK_URL`:
  ```python
  import os
  from pydantic_settings import BaseSettings

  class Settings(BaseSettings):
      # Existing settings ...
      repo_ingest_base_url: str = "https://gitingest.com"
      agents_callback_url: str = "http://localhost:8080/api/v1/internal/analysis/callback"

      class Config:
          env_file = ".env"

  settings = Settings()
  ```

- [ ] **Step 2: Create Router with active_analyses lock**
  Create API routing in `src/agenttrace/api/analysis.py` ensuring concurrency control:
  ```python
  from fastapi import APIRouter, BackgroundTasks, HTTPException, status
  from pydantic import BaseModel, UUID4
  from typing import Optional
  import asyncio

  router = APIRouter(prefix="/api/v1/analysis", tags=["analysis"])
  active_analyses = set()
  lock = asyncio.Lock()

  class AnalysisRequest(BaseModel):
      analysis_id: UUID4
      repository_id: UUID4
      snapshot_id: UUID4
      commit_sha: str
      github_url: str

  async def run_pipeline_async(req: AnalysisRequest):
      try:
          # Invoke LangGraph entry node execution (defined in Task 4/5)
          pass
      finally:
          async with lock:
              active_analyses.discard(str(req.analysis_id))

  @router.post("", status_code=status.HTTP_202_ACCEPTED)
  async def trigger_analysis(request: AnalysisRequest, background_tasks: BackgroundTasks):
      async with lock:
          analysis_id_str = str(request.analysis_id)
          if analysis_id_str in active_analyses:
              raise HTTPException(
                  status_code=status.HTTP_409_CONFLICT,
                  detail="Analysis already in progress for this analysis_id."
              )
          active_analyses.add(analysis_id_str)
      
      background_tasks.add_task(run_pipeline_async, request)
      return {"status": "queued", "message": "Analysis started asynchronously."}
  ```

- [ ] **Step 3: Register Router in Main app**
  Modify `src/agenttrace/main.py`:
  ```python
  from fastapi import FastAPI
  from agenttrace.api.analysis import router as analysis_router

  app = FastAPI()
  app.include_router(analysis_router)
  ```

- [ ] **Step 4: Create API Integration test**
  Add `tests/test_api_analysis.py` to trigger API and assert 202 vs 409 responses.
  Run: `pytest tests/test_api_analysis.py -v`
  Expected: PASS

- [ ] **Step 5: Commit**
  Run: `git add .`
  Commit: `git commit -m "feat(agenttrace): add api routers and lock guard for concurrent analyses"`

---

### Task 4: Ingestion with snapshot-aligned commit_sha (Python)

**Files:**
*   Modify: `src/agenttrace/agents/analysis/nodes/collect_snapshot.py`
*   Modify: `tests/test_collect_snapshot.py`

- [ ] **Step 1: Pass commit_sha to gitingest selector**
  Modify `collect_snapshot.py` to construct a commit_sha-specific URL if present:
  ```python
  # In collect_snapshot(state: AnalysisState)
  # Modify logic to read state["commit_sha"]
  commit_sha = state.get("commit_sha")
  github_url = state.get("github_url")
  
  if commit_sha and github_url:
      # Append commit reference to fetch snapshot-aligned codebase if supported by endpoints
      # E.g. https://gitingest.com/api/owner/repo/commit_sha
      pass
  ```

- [ ] **Step 2: Add limitation fallback**
  If gitingest fetch fails or does not support ref targeting, dynamically append a sync warning to `result["limitations"]`.

- [ ] **Step 3: Run pytest verification**
  Run: `pytest tests/test_harness_analysis.py -v`
  Expected: PASS

- [ ] **Step 4: Commit**
  Run: `git add .`
  Commit: `git commit -m "feat(agenttrace): update snapshot ingest to account for commit_sha reference"`

---

### Task 5: Complete Pipeline and Callback notification (Python)

**Files:**
*   Modify: `src/agenttrace/agents/analysis/nodes/persist_analysis.py`

- [ ] **Step 1: Implement Webhook Callback on Completion or Failure**
  Modify `src/agenttrace/agents/analysis/nodes/persist_analysis.py` to trigger callback:
  ```python
  import httpx
  from agenttrace.config import settings

  def persist_analysis(state: AnalysisState) -> AnalysisState:
      # Pack final result_json according to schema
      result_json = {
          "agent_type": state.get("agent_type"),
          "tech_stack_summary": state.get("tech_stack_summary", {}),
          "claims": state.get("evidence_signals", []), # mapping mapped signals per claim
          "limitations": state.get("quality_warnings", []),
          "missing_evidence": [],
          "followup_questions": [
              "이 프로젝트의 실제 실행 진입점(Entrypoint)은 어디인가?",
              "LangGraph의 인메모리 상태 저장(State Saving)은 어떤 방식으로 구현되어 있는가?"
          ]
      }

      # Dispatch callback REST request
      payload = {
          "analysis_id": str(state["analysis_id"]),
          "status": "COMPLETED" if state.get("status") != "FAILED" else "FAILED",
          "result_json": result_json,
          "error_message": state.get("error_message")
      }
      
      try:
          httpx.post(settings.agents_callback_url, json=payload, timeout=10.0)
      except Exception as e:
          # Log failure to dispatch webhook
          pass
      
      return state
  ```

- [ ] **Step 2: Run all backend and frontend integration test harness**
  Run: `pytest`
  Expected: PASS

- [ ] **Step 3: Commit**
  Run: `git add .`
  Commit: `git commit -m "feat(agenttrace): implement callback hook to send final output JSON to Java Backend"`

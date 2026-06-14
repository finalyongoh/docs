# Fix 적용 기록 (승인 변경 건): run_20260615_001

## 승인 변경 적용
- **`group_db_run_reports_count`**:
  - **적용 내용**: `repositories` 테이블 및 DDL 스키마 내에 `run_reports_count` 컬럼 추가 및 check 제약조건 적용.
  - **수정 파일**:
    - `artifacts/current/DB_SCHEMA.md` (before: `e61e3f0a595d3bb338cb5867f4b102d92458d5aca9ae497c7ce3e22870deb4c0`, after: `f0b0d67ac346ec96950ecbcc9bf1e71f7373b41dd9c6c43243a43a3a9070b2e4`)
    - `artifacts/current/schema_draft.sql` (before: `394d23b5aa3b4ce7076e016bd0f79755ebc2f45060feb4bf00ebd297393392aa`, after: `b38cd60253affa9c1b0d34f09e2618c84b964acb53e55a6253da18b819ffa3df`)
  - **근거**: 커뮤니티 검증 추천 버킷 정렬 지표를 DB 차원에서 신속히 쿼리할 수 있게 하고 상위 기획서 사양과 통일시킵니다.

## 승인 대기
*(없음 - 승인 완료)*

## 질문 필요
*(없음)*

## JSON 계약
```json
{
  "fixes": [
    {
      "change_group_id": "group_db_run_reports_count",
      "suggestion_ids": ["fix_001"],
      "change_risk": "approval_required",
      "status": "approved_applied",
      "affected_files": [
        {
          "path": "artifacts/current/DB_SCHEMA.md",
          "before_sha256": "e61e3f0a595d3bb338cb5867f4b102d92458d5aca9ae497c7ce3e22870deb4c0",
          "after_sha256": "f0b0d67ac346ec96950ecbcc9bf1e71f7373b41dd9c6c43243a43a3a9070b2e4"
        },
        {
          "path": "artifacts/current/schema_draft.sql",
          "before_sha256": "394d23b5aa3b4ce7076e016bd0f79755ebc2f45060feb4bf00ebd297393392aa",
          "after_sha256": "b38cd60253affa9c1b0d34f09e2618c84b964acb53e55a6253da18b819ffa3df"
        }
      ],
      "rationale": "추천 버킷 중 '커뮤니티 검증' 정렬 정책(run_reports_count DESC)을 데이터베이스 차원에서 지원하기 위해 repositories 테이블 및 DDL 스키마에 run_reports_count 컬럼과 관련 CHECK 제약조건을 추가했습니다. 사용자의 한글 승인(오타 tmddls)에 따라 적용 완료했습니다."
    }
  ]
}
```

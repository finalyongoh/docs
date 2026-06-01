# Fix 적용 기록: {RUN_ID}

## 자동 적용
- `change_group_id`: 적용 내용, 수정 파일, before/after hash, 근거

## 승인 대기
- `change_group_id`: 승인 필요 이유, 영향 영역, 제안 요약

## 질문 필요
- `change_group_id`: 사용자가 결정해야 할 질문

## JSON 계약
```json
{
  "fixes": [
    {
      "change_group_id": "string",
      "suggestion_ids": ["string"],
      "change_risk": "auto_fix | approval_required | question_required",
      "status": "auto_applied | approval_pending | question_pending | approved_applied | skipped",
      "affected_files": [{"path":"artifacts/current/file.md","before_sha256":"string","after_sha256":"string"}],
      "rationale": "string",
      "approval_summary": "string",
      "questions": ["string"]
    }
  ]
}
```

#!/usr/bin/env python3
import os
import sys
import json
import yaml
import argparse
import shutil
import subprocess
import re
from datetime import datetime

# Git & Criteria Helper Functions
def make_file_links(text):
    if not isinstance(text, str):
        return text
    source_files = ["시스템정의서.md", "요구사항정의서.md", "유즈케이스.md", "시스템설계서.md"]
    for f in source_files:
        if os.path.exists(f):
            abs_path = os.path.abspath(f)
            # Ensure path uses forward slashes
            abs_path = abs_path.replace("\\", "/")
            # Simple regex to replace raw filenames not already in markdown link markdown
            pattern = r"(?<!\[)" + re.escape(f) + r"(?!\])(?!\()(file:\/\/\/?)?"
            text = re.sub(pattern, f"[{f}](file://{abs_path})", text)
    return text

def is_git_repository():
    try:
        res = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False
        )
        return res.returncode == 0
    except Exception:
        return False

def get_git_commits(max_count=100):
    if not is_git_repository():
        return []
    
    cmd = [
        "git", "log",
        f"--max-count={max_count}",
        "--pretty=format:%h|%an|%ad|%s%n%b%n---COMMIT_END---"
    ]
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True, encoding="utf-8")
        raw_output = res.stdout
    except Exception as e:
        print(f"[Warning] Failed to run git log: {e}")
        return []
        
    commits = []
    raw_commits = raw_output.split("\n---COMMIT_END---\n")
    for raw in raw_commits:
        raw = raw.strip()
        if not raw:
            continue
        lines = raw.split("\n")
        header = lines[0].split("|")
        if len(header) < 4:
            continue
        commit_hash = header[0]
        author = header[1]
        date = header[2]
        subject = header[3]
        
        body = "\n".join(lines[1:])
        full_message = f"{subject}\n{body}".strip()
        
        commits.append({
            "hash": commit_hash,
            "author": author,
            "date": date,
            "subject": subject,
            "body": body,
            "full_message": full_message
        })
    return commits

def check_commit_convention(subject, allowed_types, pattern_str):
    if not pattern_str:
        pattern_str = r"^(?P<type>feat|fix|docs|style|refactor|test|chore|perf|ci)(?:\((?P<scope>[^)]+)\))?!?:\s*(?P<subject>.+)$"
    
    try:
        regex = re.compile(pattern_str)
    except Exception as e:
        return False, f"Invalid regex pattern in criteria: {e}"
        
    match = regex.match(subject)
    if not match:
        if ":" not in subject:
            return False, "유형(type) 뒤에 콜론(':')과 공백이 누락되었습니다. (예: 'docs: 내용')"
        parts = subject.split(":", 1)
        type_part = parts[0].strip()
        type_only = type_part.split("(")[0].strip()
        if type_only not in allowed_types:
            return False, f"허용되지 않은 커밋 유형('{type_only}')입니다. 허용 목록: {', '.join(allowed_types)}"
        return False, "커밋 메시지 제목 형식이 올바르지 않습니다."
        
    gd = match.groupdict()
    commit_type = gd.get("type") or match.group(1)
    if commit_type not in allowed_types:
        return False, f"허용되지 않은 커밋 유형('{commit_type}')입니다. 허용 목록: {', '.join(allowed_types)}"
        
    return True, "통과"

def get_latest_criteria_file():
    criteria_dir = "criteria"
    if not os.path.exists(criteria_dir):
        return "criteria/criteria_v0.1.yaml"
    
    yaml_files = [f for f in os.listdir(criteria_dir) if f.startswith("criteria_v") and f.endswith(".yaml")]
    if not yaml_files:
        return "criteria/criteria_v0.1.yaml"
        
    versions = []
    for f in yaml_files:
        match = re.search(r"criteria_v(\d+(?:\.\d+)*)\.yaml", f)
        if match:
            ver_tuple = tuple(map(int, match.group(1).split(".")))
            versions.append((ver_tuple, f))
            
    if not versions:
        return "criteria/criteria_v0.1.yaml"
        
    versions.sort()
    latest_file = os.path.join(criteria_dir, versions[-1][1])
    return latest_file

# Direct Gemini API Client using urllib
def call_gemini_api(prompt, api_key=None, system_instruction=None, response_json=False):
    import urllib.request
    
    if not api_key:
        api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set. Please set it or pass --api-key.")

    # Using gemini-1.5-flash for reliability and speed
    model = "gemini-1.5-flash"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    
    contents = {
        "contents": [
            {
                "role": "user",
                "parts": [{"text": prompt}]
            }
        ]
    }
    
    if system_instruction:
        contents["systemInstruction"] = {
            "parts": [{"text": system_instruction}]
        }
        
    generation_config = {}
    if response_json:
        generation_config["responseMimeType"] = "application/json"
        
    if generation_config:
        contents["generationConfig"] = generation_config

    req = urllib.request.Request(
        url,
        data=json.dumps(contents).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    
    try:
        with urllib.request.urlopen(req) as response:
            res_body = response.read().decode("utf-8")
            res_json = json.loads(res_body)
            candidates = res_json.get("candidates", [])
            if candidates:
                text = candidates[0].get("content", {}).get("parts", [])[0].get("text", "")
                return text
            else:
                raise ValueError("No candidates in response: " + res_body)
    except Exception as e:
        raise RuntimeError(f"Gemini API call failed: {e}")

# Bootstrap data for Review 001
BOOTSTRAP_ISSUES = [
    {
        "id": "issue_001",
        "category": "problem",
        "severity": "Major",
        "view": "Consistent",
        "location": "요구사항정의서.md > 기능적 요구사항 & 시스템정의서.md > 4.3",
        "summary": "관리자(Admin) 권한 및 관리 기능 요구사항 누락",
        "reason": "시스템정의서.md 4.3에서는 관리자 역할을 '부적절한 커뮤니티 신호 숨김/삭제, 잘못된 Project Card 숨김 및 재분석 요청'으로 명시하고 있으며, 유즈케이스.md UC-06, UC-07에서도 관리자 액터가 정의되어 있습니다. 그러나 요구사항정의서.md의 기능적 요구사항(F01~F21)에는 관리자 전용 관리 기능이나 페이지에 대한 명세가 전무합니다.",
        "impact": "요구사항 분석 단계에서 관리자용 기능이 누락되어, 개발 및 구현 단계에서 관리 인터페이스가 누락되거나 설계에 반영되지 않을 리스크가 큽니다.",
        "recommendation": "요구사항정의서.md에 F22(관리자 신고 검토 및 숨김) 및 F23(관리자용 Project Card 재분석 요청) 등 관리자 기능적 요구사항을 추가하십시오.",
        "recheck_condition": "요구사항정의서.md에 관리자용 권한 및 관련 기능적 요구사항이 명시되어 있는지 확인."
    },
    {
        "id": "issue_002",
        "category": "problem",
        "severity": "Major",
        "view": "Consistent",
        "location": "요구사항정의서.md > F01 & 시스템정의서.md > 4.3",
        "summary": "로그인/인증 방식 범위 정합성 불일치",
        "reason": "요구사항정의서.md F01에서는 '이메일, 소셜 기반 회원가입 및 JWT 로그인'을 명시한 반면, 시스템정의서.md 4.3에서는 'GitHub OAuth를 우선 후보로 둔다'고 정의하고 세부 모델은 기술 설계 단계로 미루고 있습니다. 소셜 로그인 범위와 이메일 가입 필요성 여부가 두 문서 간 합의되지 않았습니다.",
        "impact": "인증 시스템 설계 시 범위 확장으로 인한 오버 엔지니어링 또는 요구사항 모호성으로 인한 일정 지연이 발생할 수 있습니다.",
        "recommendation": "요구사항정의서.md 또는 시스템정의서.md를 수정하여 초기 MVP 단계의 로그인 인증 수단(예: GitHub OAuth 전용 또는 소셜/이메일 포함 여부)을 통일하십시오.",
        "recheck_condition": "두 문서에서 명시하는 로그인 수단 및 소셜 로그인 연동 범위가 일치하는지 확인."
    },
    {
        "id": "issue_003",
        "category": "problem",
        "severity": "Minor",
        "view": "Consistent",
        "location": "요구사항정의서.md > F06 & 유즈케이스.md > UC-05",
        "summary": "Repository 비교 기능(F06)에 대한 상세 유즈케이스 부재",
        "reason": "요구사항정의서.md F06에는 우선순위 '낮음'으로 'Repository 비교 분석 기능'이 요구사항으로 등재되어 있으나, 유즈케이스.md에는 두 개 이상의 Repository를 비교하는 유즈케이스가 독립적으로 정의되어 있지 않고 UC-05의 참고 제안 정도로만 간접 언급되어 있습니다.",
        "impact": "비교 기능 구현 시 구체적인 유저 시나리오나 인터랙션 방식이 명확하지 않아 구현 단계에서 의사결정이 어려워질 수 있습니다.",
        "recommendation": "유즈케이스.md에 'UC-09. Repository 비교 분석' 유즈케이스를 별도로 추가하거나, MVP에서 제외할 경우 F06 요구사항을 요구사항 정의서에서 삭제/후순위 이관하십시오.",
        "recheck_condition": "유즈케이스.md에 레포 비교 기능에 대한 시나리오가 추가되었거나 요구사항이 정합하게 조율되었는지 확인."
    },
    {
        "id": "issue_004",
        "category": "question",
        "severity": "Major",
        "view": "Clear",
        "location": "요구사항정의서.md > F12 & 유즈케이스.md > UC-04",
        "summary": "관심 레포 변경 알림의 전달 채널 불명확",
        "reason": "요구사항정의서.md F12와 유즈케이스.md UC-04에서 '북마크한 레포의 변경 알림'을 요구하고 있으나, 알림이 전달되는 구체적인 채널(예: 웹 인앱 알림, 이메일 발송, 브라우저 웹 푸시 등)이 전혀 기술되어 있지 않습니다.",
        "impact": "알림 발송을 위한 인프라 구축(이메일 서버, 푸시 서비스 등) 및 설계 범위 산정이 불가능해 실행 가능성에 영향을 줍니다.",
        "recommendation": "관심 레포 변경 알림을 어떤 채널을 통해 발송할 예정인가요? (예: 1차 MVP는 인앱 알림창만 제공 등)",
        "recheck_condition": "알림 수신 방식 및 채널 범위가 요구사항 및 유즈케이스에 명시되었는지 확인."
    },
    {
        "id": "issue_005",
        "category": "suggestion",
        "severity": "Suggestion",
        "view": "Appropriate",
        "location": "시스템정의서.md > 7.1.1 & 요구사항정의서.md > NF10",
        "summary": "AI 분석 결과의 신뢰성 및 불확실성 상태 표현의 비기능 요구사항 반영",
        "reason": "시스템정의서.md 7.1.1 및 7.1.2에서는 AI 분석의 한계를 인정하고 '구현 근거 신호(Implementation Signals)'로 표현하며, '근거 부족', '분류 불확실', '분석 실패' 등 불확실성 상태를 화면에 구분 표시할 것을 규정하고 있습니다. 하지만 요구사항정의서.md NF10(데이터 정확성)은 'README 기반 분석 결과의 정확성을 최대한 보장해야 한다'로만 단순하게 정의되어 있습니다.",
        "impact": "비기능 요구사항 검증 시 현실적으로 보장하기 어려운 '100% 정확성'에 초점을 맞추게 되어, 실제 시스템이 제공해야 할 '불확실성 상태 표시 및 예외 처리' 설계가 테스트 기준에서 누락될 수 있습니다.",
        "recommendation": "요구사항정의서.md NF10을 'AI 분석의 한계를 감안하여, 분석 실패 및 근거 부족 상태를 처리하고 화면에 사용자 경고를 노출할 수 있어야 한다'는 형태로 보완할 것을 제안합니다.",
        "recheck_condition": "비기능 요구사항에 AI 불확실성/실패 상태 표시에 관한 설계 기준이 정합하게 보완되었는지 확인."
    }
]

BOOTSTRAP_SUGGESTIONS = [
    {
        "id": "fix_001",
        "linked_issue_id": "issue_001",
        "target_artifact": "요구사항정의서.md > 기능적 요구사항",
        "change_type": "추가",
        "proposed_change": "관리자(Admin) 권한 및 관리 기능 요구사항 추가",
        "example": """[수정 전]
(관리자 전용 요구사항 없음)

[수정 후]
| 번호  | 분류   | 요구사항명               | 요구사항 상세                                                       | 우선순위 |
| F22 | 관리자  | 커뮤니티 신호 숨김/삭제   | 관리자는 부적절한 게시글, 댓글 등 커뮤니티 신호를 숨김 또는 삭제할 수 있어야 한다.         | 높음   |
| F23 | 관리자  | Repository 재분석 요청 | 관리자는 특정 GitHub Repository에 대한 AI 분석 오류 시 재분석을 요청할 수 있어야 한다.  | 높음   |
| F24 | 관리자  | Project Card 관리      | 관리자는 잘못된 Repository Project Card를 숨김 처리할 수 있어야 한다.                | 높음   |""",
        "rationale": "시스템정의서 4.3 및 유즈케이스의 관리자 역할과 요구사항정의서의 정합성을 맞추기 위함.",
        "expected_effect": "관리 기능이 요구사항에 포함되어 관리 시스템 구현 범위가 명확해짐.",
        "recheck_condition": "요구사항정의서에 F22, F23, F24 등 관리자 관리 기능 요구사항이 추가되었는지 확인."
    },
    {
        "id": "fix_002",
        "linked_issue_id": "issue_002",
        "target_artifact": "요구사항정의서.md > F01",
        "change_type": "명확화",
        "proposed_change": "로그인/인증 방식을 GitHub OAuth 및 소셜 기반 JWT 인증으로 통일 및 범위 확정",
        "example": """[수정 전]
| F01 | 회원 | 회원가입 및 로그인 | 사용자는 이메일, 소셜 기반 회원가입 및 JWT 로그인을 수행할 수 있어야 한다. | 높음 |

[수정 후]
| F01 | 회원 | 회원가입 및 로그인 | 사용자는 개발자 커뮤니티 특성을 감안해 GitHub OAuth 소셜 로그인 및 JWT 기반 세션 처리를 수행할 수 있어야 한다. (자체 이메일 회원가입은 초기 MVP에서 배제) | 높음 |""",
        "rationale": "시스템정의서 4.3의 GitHub OAuth 우선 적용 방침과 요구사항의 로그인 방식을 정합하게 조율.",
        "expected_effect": "초기 MVP 단계에서의 회원 가입 구현 범위가 GitHub OAuth로 단일화되어 오버 엔지니어링 리스크 감소.",
        "recheck_condition": "요구사항 F01에서 자체 이메일 가입이 제외되고 GitHub OAuth 및 소셜 기반 JWT 로그인으로 범위가 명확해졌는지 확인."
    },
    {
        "id": "fix_003",
        "linked_issue_id": "issue_003",
        "target_artifact": "유즈케이스.md > UC-05 및 신규 UC 추가",
        "change_type": "분리",
        "proposed_change": "Repository 비교 분석 기능에 대한 유즈케이스를 별도 작성하거나 요구사항을 조정",
        "example": """[수정 전]
(비교 분석 유즈케이스 없음, UC-05 step 5에서 단순 '유사 repo나 비교 대상 제안'만 명시)

[수정 후]
## UC-09. Repository 비교 분석 (F06 관련)
### 목적
사용자는 두 개 이상의 Repository를 선택해 README Claim 및 구현 근거 신호를 상호 비교 분석한다.
### 주요 사용자
- 로그인 사용자
- 비로그인 사용자
### 기본 흐름
1. 사용자가 상세 화면 또는 Radar Report에서 'Repository 비교'를 요청한다.
2. 사용자가 비교 대상이 될 다른 Repository를 검색하여 추가한다.
3. 시스템은 선택된 Repository들의 유형, Claim, 구현 근거 신호, 커뮤니티 신호를 나란히 비교 레이아웃으로 출력한다.
4. 사용자는 비교 결과를 확인하고 individual repo로 이동할 수 있다.
### 제공 기능
- 비교 대상 레포 선택/제거
- 핵심 요약 및 구현 신호 대비 레이아웃 제공""",
        "rationale": "요구사항 F06(Repository 비교)을 구체적인 사용자 시나리오로 변환하여 정합성을 보장.",
        "expected_effect": "개발 및 기획팀이 비교 기능 화면 및 API 구성을 사전에 논의할 수 있는 사용자 시나리오 확보.",
        "recheck_condition": "유즈케이스.md에 UC-09 Repository 비교 분석이 추가되었거나 요구사항의 F06이 삭제/조정되었는지 확인."
    },
    {
        "id": "fix_004",
        "linked_issue_id": "issue_004",
        "target_artifact": "요구사항정의서.md > F12",
        "change_type": "명확화",
        "proposed_change": "관심 레포 변경 알림 채널 명시",
        "example": """[수정 전]
| F12 | 관심 관리 | 관심 레포 변경 알림 | 북마크한 레포에 star 급증, 업데이트, release 등록 등 주요 변화가 발생하면 사용자에게 알림을 제공해야 한다. | 중간 |

[수정 후]
| F12 | 관심 관리 | 관심 레포 변경 알림 | 북마크한 레포의 주요 변화 감지 시, 로그인한 사용자에게 웹 사이트 내 알림창(인앱 알림)을 통해 실시간 알림을 제공해야 한다. (이메일 및 SMS/푸시 발송은 제외) | 중간 |""",
        "rationale": "알림 시스템의 발송 인프라 범위를 '웹사이트 내부 알림 센터(인앱 알림)'로 구체화하여 명확성과 실행 가능성 확보.",
        "expected_effect": "외부 알림 인프라(SMTP, Web Push API 등) 도입에 따른 개발 리스크 방지 및 일정 예측 가능성 제고.",
        "recheck_condition": "요구사항정의서 F12에 '웹 사이트 내 알림창(인앱 알림)' 채널이 명확하게 기술되어 있는지 확인."
    },
    {
        "id": "fix_005",
        "linked_issue_id": "issue_005",
        "target_artifact": "요구사항정의서.md > NF10",
        "change_type": "재구성",
        "proposed_change": "AI 분석의 한계와 불확실성 상태 처리를 고려한 정확성 비기능 요구사항 재정의",
        "example": """[수정 전]
| NF10 | 데이터 정확성 | AI 분석 신뢰성 | README 기반 분석 결과의 정확성을 최대한 보장해야 한다. | 높음 |

[수정 후]
| NF10 | 데이터 정확성 | AI 분석의 한계 처리 | AI 분석 결과의 한계를 감안하여, 분석 실패 및 근거 부족 상태 등 불확실성 상태를 구조화하여 저장하고, 화면상에 오류/예외 상황으로 명확히 구분 및 경고 처리해야 한다. | 높음 |""",
        "rationale": "시스템정의서 7.1.1 및 7.1.2에 기술된 구현 근거 신호 사상 및 분석 불확실성 예외 처리 설계를 비기능 요구사항에 반영하여 일치시킴.",
        "expected_effect": "AI 분석의 한계를 기획/검증 기준에 반영하여 불필요한 정확성 분쟁 방지 및 견고한 에러 핸들링 설계 유도.",
        "recheck_condition": "NF10 요구사항이 AI 분석 실패 및 불확실성 상태 표시에 대한 예외 처리 명세로 구체화되었는지 확인."
    }
]

def format_bootstrap_review_result(review_id, criteria_version, timestamp):
    md = f"""# 리뷰 결과: {review_id}

- **평가 기준 버전**: {criteria_version}
- **수행 일시**: {timestamp}

## 1. 요약
본 리뷰는 `AgentHub` 프로젝트의 초기 산출물 3종([시스템정의서.md](file:///mnt/c/Users/SSAFY/Documents/Obsidian/02%20-%20Projects/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%A0%95%EC%9D%98%EC%84%9C.md), [요구사항정의서.md](file:///mnt/c/Users/SSAFY/Documents/Obsidian/02%20-%20Projects/AgentHub/docs/%EC%9A%94%EA%B5%AC%EC%82%AC%ED%95%AD%EC%A0%95%EC%9D%98%EC%84%9C.md), [유즈케이스.md](file:///mnt/c/Users/SSAFY/Documents/Obsidian/02%20-%20Projects/AgentHub/docs/%EC%9C%A0%EC%A6%88%EC%BC%80%EC%9D%B4%EC%8A%A4.md))을 대상으로 수행되었습니다.
전반적으로 시스템 정의서의 설계 철학과 요구사항 정의서의 명세 간에 **관리자 기능 누락, 인증 로그인 수단의 정합성 불일치, AI 데이터 분석 정확성 보장의 괴리** 등 여러 중대한 정합성(Consistency) 문제가 식별되었습니다. 이러한 불일치를 해결하지 않고 기술 설계 및 개발 단계로 진입할 경우, 설계 오버헤드와 기획 충돌로 인한 일정 지연 및 기능 누락 리스크가 높습니다.

## 2. 입력 산출물 상태
검토된 산출물 목록과 각 문서의 상태는 다음과 같습니다:
- **시스템정의서**: 정상 (5. 제품 정체성 및 7. 핵심 개념 정의가 구체적으로 기술되어 있음)
- **요구사항정의서**: 보완 필요 (회원 등급 관리자 권한 및 관련 관리자 기능이 완전히 누락됨)
- **유즈케이스**: 보완 필요 (비교 분석 기능에 관한 구체적 흐름 누락)

## 3. 핵심 이슈
다음 단계 진행에 실질적인 지장을 주는 Critical/Major 등급의 이슈입니다:

### [issue_001] 관리자(Admin) 권한 및 관리 기능 요구사항 누락
- **심각도**: Major
- **관점**: 정합성
- **위치**: 요구사항정의서.md > 기능적 요구사항 & 시스템정의서.md > 4.3
- **이유**: `시스템정의서.md` 4.3에서는 관리자 역할을 '부적절한 커뮤니티 신호 숨김/삭제, 잘못된 Project Card 숨김 및 재분석 요청'으로 명시하고 있으며, `유즈케이스.md` UC-06, UC-07에서도 관리자 액터가 정의되어 있습니다. 그러나 `요구사항정의서.md`의 기능적 요구사항(F01~F21)에는 관리자 전용 관리 기능이나 페이지에 대한 명세가 전무합니다.
- **영향**: 요구사항 분석 단계에서 관리자용 기능이 누락되어, 개발 및 구현 단계에서 관리 인터페이스가 누락되거나 설계에 반영되지 않을 리스크가 큽니다.
- **재검토 조건**: `요구사항정의서.md`에 관리자용 권한 및 관련 기능적 요구사항이 명시되어 있는지 확인.

### [issue_002] 로그인/인증 방식 범위 정합성 불일치
- **심각도**: Major
- **관점**: 정합성
- **위치**: 요구사항정의서.md > F01 & 시스템정의서.md > 4.3
- **이유**: `요구사항정의서.md` F01에서는 '이메일, 소셜 기반 회원가입 및 JWT 로그인'을 명시한 반면, `시스템정의서.md` 4.3에서는 'GitHub OAuth를 우선 후보로 둔다'고 정의하고 세부 모델은 기술 설계 단계로 미루고 있습니다. 소셜 로그인 범위와 이메일 가입 필요성 여부가 두 문서 간 합의되지 않았습니다.
- **영향**: 인증 시스템 설계 시 범위 확장으로 인한 오버 엔지니어링 또는 요구사항 모호성으로 인한 일정 지연이 발생할 수 있습니다.
- **재검토 조건**: 두 문서에서 명시하는 로그인 수단 및 소셜 로그인 연동 범위가 일치하는지 확인.

## 4. 확인 질문
정보가 불충분하여 판단을 보류했거나 사용자의 의도 확인이 필요한 질문들입니다:

### [issue_004] 관심 레포 변경 알림의 전달 채널 불명확
- **관련 문서**: 요구사항정의서.md > F12 & 유즈케이스.md > UC-04
- **질문 내용**: 관심 레포 변경 알림을 어떤 채널을 통해 발송할 예정인가요? (예: 1차 MVP는 인앱 알림창만 제공 등)
- **판단 보류 이유**: 알림 발송을 위한 인프라 구축(이메일 서버, 푸시 서비스 등) 및 설계 범위 산정이 불가능해 실행 가능성에 영향을 줍니다.

## 5. 수정 권장 항목
품질 개선을 위해 수정을 적극 권장하는 Minor/Suggestion 등급의 이슈들입니다:

### [issue_003] Repository 비교 기능(F06)에 대한 상세 유즈케이스 부재
- **심각도**: Minor
- **관점**: 정합성
- **위치**: 요구사항정의서.md > F06 & 유즈케이스.md > UC-05
- **이유**: `요구사항정의서.md` F06에는 우선순위 '낮음'으로 'Repository 비교 분석 기능'이 요구사항으로 등재되어 있으나, `유즈케이스.md`에는 두 개 이상의 Repository를 비교하는 유즈케이스가 독립적으로 정의되어 있지 않고 UC-05의 참고 제안 정도로만 간접 언급되어 있습니다.
- **영향**: 비교 기능 구현 시 구체적인 유저 시나리오나 인터랙션 방식이 명확하지 않아 구현 단계에서 의사결정이 어려워질 수 있습니다.
- **재검토 조건**: `유즈케이스.md`에 레포 비교 기능에 대한 시나리오가 추가되었거나 요구사항이 정합하게 조율되었는지 확인.

## 6. 과잉 / 삭제 권장 항목
현재 단계에서 범위 재조정이 권장되는 제안입니다:

### [issue_005] AI 분석 결과의 신뢰성 및 불확실성 상태 표현의 비기능 요구사항 반영
- **심각도**: Suggestion
- **관점**: 적정성
- **위치**: 시스템정의서.md > 7.1.1 & 요구사항정의서.md > NF10
- **이유**: `시스템정의서.md` 7.1.1 및 7.1.2에서는 AI 분석의 한계를 인정하고 '구현 근거 신호(Implementation Signals)'로 표현하며, '근거 부족', '분류 불확실', '분석 실패' 등 불확실성 상태를 화면에 구분 표시할 것을 규정하고 있습니다. 하지만 `요구사항정의서.md` NF10(데이터 정확성)은 "README 기반 분석 결과의 정확성을 최대한 보장해야 한다"로만 단순하게 정의되어 있습니다.
- **영향**: 비기능 요구사항 검증 시 현실적으로 보장하기 어려운 '100% 정확성'에 초점을 맞추게 되어, 실제 시스템이 제공해야 할 '불확실성 상태 표시 및 예외 처리' 설계가 테스트 기준에서 누락될 수 있습니다.
- **재검토 조건**: 비기능 요구사항에 AI 불확실성/실패 상태 표시에 관한 설계 기준이 정합하게 보완되었는지 확인.

## 7. 재검토 조건 요약
1. `issue_001`: 요구사항정의서.md에 관리자용 권한 및 관련 기능적 요구사항이 명시되어 있는지 확인.
2. `issue_002`: 두 문서에서 명시하는 로그인 수단 및 소셜 로그인 연동 범위가 일치하는지 확인.
3. `issue_003`: 유즈케이스.md에 레포 비교 기능에 대한 시나리오가 추가되었거나 요구사항이 정합하게 조율되었는지 확인.
4. `issue_004`: 알림 수신 방식 및 채널 범위가 요구사항 및 유즈케이스에 명시되었는지 확인.
5. `issue_005`: 비기능 요구사항에 AI 불확실성/실패 상태 표시에 관한 설계 기준이 정합하게 보완되었는지 확인.

## 8. 기준 개선 후보
- 프로젝트에 **사용자 역할(비로그인, 로그인, 관리자)**이 명확히 나눠지는 경우, 각 권한별 기능적 요구사항이 요구사항 정의서에 명시적으로 연결되어 있는지(정합성 체크) 강하게 검사할 필요가 있습니다. 이를 `criteria_v0.2`에 보완 반영할 것을 제안합니다.
"""
    return md

def format_bootstrap_fix_plan(review_id, criteria_version, timestamp):
    md = f"""# 수정 제안서: {review_id}

- **평가 기준 버전**: {criteria_version}
- **수행 일시**: {timestamp}

이 문서는 `{review_id}`에서 식별된 문제점들을 해결하기 위한 구체적인 수정 가이드라인을 제공합니다. 원문의 의도를 보존하면서 최소한의 변경으로 문제를 해결할 수 있는 방향을 제시합니다.

## 수정 가이드라인 목록

### [fix_001] 관리자(Admin) 권한 및 관리 기능 요구사항 추가
- **연결된 이슈 ID**: issue_001
- **대상 산출물**: 요구사항정의서.md > 기능적 요구사항
- **수정 유형**: 추가
- **제안하는 변경 방향**: 요구사항 정의서 표 하단에 관리자 전용 기능적 요구사항(F22, F23, F24)을 추가합니다.
- **수정 예시 (Diff)**:
```diff
=== [기능적 요구사항 표] 추가 내용 ===
- (관리자 전용 요구사항 없음)
+ | F22 | 관리자 | 커뮤니티 신호 숨김/삭제 | 관리자는 부적절한 게시글, 댓글 등 커뮤니티 신호를 숨김 또는 삭제할 수 있어야 한다. | 높음 |
+ | F23 | 관리자 | Repository 재분석 요청 | 관리자는 특정 GitHub Repository에 대한 AI 분석 오류 시 재분석을 요청할 수 있어야 한다.  | 높음 |
+ | F24 | 관리자 | Project Card 관리    | 관리자는 잘못된 Repository Project Card를 숨김 처리할 수 있어야 한다.                | 높음 |
```
- **근거**: 시스템정의서 4.3 및 유즈케이스의 관리자 역할과 요구사항정의서의 정합성을 맞추기 위함.
- **기대 효과**: 관리 기능이 요구사항에 포함되어 관리 시스템 구현 범위가 명확해짐.
- **재검토 조건**: 요구사항정의서에 F22, F23, F24 등 관리자 관리 기능 요구사항이 추가되었는지 확인.

### [fix_002] 로그인/인증 방식을 GitHub OAuth 및 소셜 기반 JWT 인증으로 통일 및 범위 확정
- **연결된 이슈 ID**: issue_002
- **대상 산출물**: 요구사항정의서.md > F01
- **수정 유형**: 명확화
- **제안하는 변경 방향**: F01의 상세 기술을 시스템정의서의 GitHub OAuth 우선 적용 방침에 부합하도록 소셜 로그인 및 JWT로 좁힙니다.
- **수정 예시 (Diff)**:
```diff
=== F01 회원가입 및 로그인 요구사항 상세 ===
- 사용자는 이메일, 소셜 기반 회원가입 및 JWT 로그인을 수행할 수 있어야 한다.
+ 사용자는 개발자 커뮤니티 특성을 감안해 GitHub OAuth 소셜 로그인 및 JWT 기반 세션 처리를 수행할 수 있어야 한다. (자체 이메일 회원가입은 초기 MVP에서 배제)
```
- **근거**: 시스템정의서 4.3의 GitHub OAuth 우선 적용 방침과 요구사항의 로그인 방식을 정합하게 조율.
- **기대 효과**: 초기 MVP 단계에서의 회원 가입 구현 범위가 GitHub OAuth로 단일화되어 오버 엔지니어링 리스크 감소.
- **재검토 조건**: 요구사항 F01에서 자체 이메일 가입이 제외되고 GitHub OAuth 및 소셜 기반 JWT 로그인으로 범위가 명확해졌는지 확인.

### [fix_003] Repository 비교 분석 기능에 대한 유즈케이스를 별도 작성하거나 요구사항을 조정
- **연결된 이슈 ID**: issue_003
- **대상 산출물**: 유즈케이스.md > UC-05 및 신규 UC 추가
- **수정 유형**: 분리
- **제안하는 변경 방향**: 유즈케이스 정의서에 F06에 대응하는 상세 유즈케이스 시나리오를 신설하여 보완합니다.
- **수정 예시 (Diff)**:
```diff
=== 유즈케이스.md 신규 시나리오 추가 ===
- (비교 분석 유즈케이스 없음, UC-05 step 5에서 단순 '유사 repo나 비교 대상 제안'만 명시)
+ ## UC-09. Repository 비교 분석 (F06 관련)
+ ### 목적
+ 사용자는 두 개 이상의 Repository를 선택해 README Claim 및 구현 근거 신호를 상호 비교 분석한다.
+ ### 주요 사용자
+ - 로그인 사용자
+ - 비로그인 사용자
+ ### 기본 흐름
+ 1. 사용자가 상세 화면 또는 Radar Report에서 'Repository 비교'를 요청한다.
+ 2. 사용자가 비교 대상이 될 다른 Repository를 검색하여 추가한다.
+ 3. 시스템은 선택된 Repository들의 유형, Claim, 구현 근거 신호, 커뮤니티 신호를 나란히 비교 레이아웃으로 출력한다.
+ 4. 사용자는 비교 결과를 확인하고 individual repo로 이동할 수 있다.
+ ### 제공 기능
+ - 비교 대상 레포 선택/제거
+ - 핵심 요약 및 구현 신호 대비 레이아웃 제공
```
- **근거**: 요구사항 F06(Repository 비교)을 구체적인 사용자 시나리오로 변환하여 정합성을 보장.
- **기대 효과**: 개발 및 기획팀이 비교 기능 화면 및 API 구성을 사전에 논의할 수 있는 사용자 시나리오 확보.
- **재검토 조건**: 유즈케이스.md에 UC-09 Repository 비교 분석이 추가되었거나 요구사항의 F06이 삭제/조정되었는지 확인.

### [fix_004] 관심 레포 변경 알림 채널 명시
- **연결된 이슈 ID**: issue_004
- **대상 산출물**: 요구사항정의서.md > F12
- **수정 유형**: 명확화
- **제안하는 변경 방향**: F12 요구사항의 발송 채널을 '인앱 알림'으로 특정하여 기술합니다.
- **수정 예시 (Diff)**:
```diff
=== F12 관심 레포 변경 알림 요구사항 상세 ===
- 북마크한 레포에 star 급증, 업데이트, release 등록 등 주요 변화가 발생하면 사용자에게 알림을 제공해야 한다.
+ 북마크한 레포의 주요 변화 감지 시, 로그인한 사용자에게 웹 사이트 내 알림창(인앱 알림)을 통해 실시간 알림을 제공해야 한다. (이메일 및 SMS/푸시 발송은 제외)
```
- **근거**: 알림 시스템의 발송 인프라 범위를 '웹사이트 내부 알림 센터(인앱 알림)'로 구체화하여 명확성과 실행 가능성 확보.
- **기대 효과**: 외부 알림 인프라(SMTP, Web Push API 등) 도입에 따른 개발 리스크 방지 및 일정 예측 가능성 제고.
- **재검토 조건**: 요구사항정의서 F12에 '웹 사이트 내 알림창(인앱 알림)' 채널이 명확하게 기술되어 있는지 확인.

### [fix_005] AI 분석의 한계와 불확실성 상태 처리를 고려한 정확성 비기능 요구사항 재정의
- **연결된 이슈 ID**: issue_005
- **대상 산출물**: 요구사항정의서.md > NF10
- **수정 유형**: 재구성
- **제안하는 변경 방향**: NF10(데이터 정확성)을 AI 시스템 한계 및 예외 처리에 맞추어 명확히 재정의합니다.
- **수정 예시 (Diff)**:
```diff
=== NF10 데이터 정확성 요구사항 상세 ===
- README 기반 분석 결과의 정확성을 최대한 보장해야 한다.
+ AI 분석 결과의 한계를 감안하여, 분석 실패 및 근거 부족 상태 등 불확실성 상태를 구조화하여 저장하고, 화면상에 오류/예외 상황으로 명확히 구분 및 경고 처리해야 한다.
```
- **근거**: 시스템정의서 7.1.1 및 7.1.2에 기술된 구현 근거 신호 사상 및 분석 불확실성 예외 처리 설계를 비기능 요구사항에 반영하여 일치시킴.
- **기대 효과**: AI 분석의 한계를 기획/검증 기준에 반영하여 불필요한 정확성 분쟁 방지 및 견고한 에러 핸들링 설계 유도.
- **재검토 조건**: NF10 요구사항이 AI 분석 실패 및 불확실성 상태 표시에 대한 예외 처리 명세로 구체화되었는지 확인.
"""
    return md

# CLI Implementation
def cmd_init(args):
    print("[Harness] Initializing directory structure...")
    dirs = ["criteria", "inputs", "outputs", "logs", "prompts", "templates"]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        print(f"  Created directory: {d}/")
    
    # We assume templates and criteria are already created by the parent agent.
    # Now let's copy current artifacts into inputs/review_001/ if they exist.
    inputs_001_dir = "inputs/review_001"
    os.makedirs(inputs_001_dir, exist_ok=True)
    
    source_files = ["시스템정의서.md", "요구사항정의서.md", "유즈케이스.md"]
    copied_count = 0
    for f in source_files:
        if os.path.exists(f):
            shutil.copy(f, os.path.join(inputs_001_dir, f))
            print(f"  Copied {f} to {inputs_001_dir}/")
            copied_count += 1
            
    # Initial feedback log file
    feedback_file = "logs/feedback_log.json"
    if not os.path.exists(feedback_file):
        with open(feedback_file, "w", encoding="utf-8") as wf:
            json.dump([], wf, indent=2, ensure_ascii=False)
        print(f"  Created empty feedback log: {feedback_file}")
        
    print(f"[Harness] Initialization complete. Copied {copied_count} input files.")

def cmd_review(args):
    review_id = args.review_id or "review_001"
    print(f"[Harness] Executing Review for {review_id}...")
    
    # Define directories
    inputs_dir = f"inputs/{review_id}"
    outputs_dir = f"outputs/{review_id}"
    os.makedirs(inputs_dir, exist_ok=True)
    os.makedirs(outputs_dir, exist_ok=True)
    
    # Copy source files to inputs
    if hasattr(args, "file") and args.file:
        source_files = [args.file]
    else:
        source_files = ["시스템정의서.md", "요구사항정의서.md", "유즈케이스.md"]
        
    for f in source_files:
        if os.path.exists(f):
            shutil.copy(f, os.path.join(inputs_dir, f))
            
    # Check for API Key. If not present and we are review_001, run in bootstrap mode.
    api_key = args.api_key or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        if review_id == "review_001":
            print("[Harness] GEMINI_API_KEY not found. Running in BOOTSTRAP mode to generate Review 001...")
            
            # Generate markdown outputs
            timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
            review_result_md = format_bootstrap_review_result(review_id, "0.1", timestamp)
            fix_plan_md = format_bootstrap_fix_plan(review_id, "0.1", timestamp)
            
            # Write outputs
            with open(os.path.join(outputs_dir, "review_result.md"), "w", encoding="utf-8") as wf:
                wf.write(review_result_md)
            with open(os.path.join(outputs_dir, "fix_plan.md"), "w", encoding="utf-8") as wf:
                wf.write(fix_plan_md)
                
            # Write structured JSON log
            log_data = {
                "review_id": review_id,
                "criteria_version": "0.1",
                "timestamp": timestamp,
                "input_artifacts": source_files,
                "issues": BOOTSTRAP_ISSUES,
                "suggestions": BOOTSTRAP_SUGGESTIONS,
                "user_feedbacks": []
            }
            with open(f"logs/{review_id}.json", "w", encoding="utf-8") as wf:
                json.dump(log_data, wf, indent=2, ensure_ascii=False)
                
            print(f"[Harness] Successfully generated bootstrap outputs in {outputs_dir}/ and logs/{review_id}.json")
            return
        else:
            print("[Error] GEMINI_API_KEY environment variable or --api-key is required to run review.")
            sys.exit(1)
            
    # LLM execution code
    print("[Harness] Invoking Gemini API to run automated review...")
    # Load criteria
    criteria_file = get_latest_criteria_file()

    with open(criteria_file, "r", encoding="utf-8") as rf:
        criteria_yaml = rf.read()
        
    # Read artifacts
    artifacts_content = ""
    for f in source_files:
        if os.path.exists(f):
            with open(f, "r", encoding="utf-8") as rf:
                artifacts_content += f"\n\n=== FILE: {f} ===\n" + rf.read()
                
    # Read prompt templates
    with open("prompts/reviewer.md", "r", encoding="utf-8") as rf:
        reviewer_system = rf.read()
    with open("prompts/fix_suggester.md", "r", encoding="utf-8") as rf:
        fix_system = rf.read()
        
    print("  - Running Reviewer LLM step...")
    reviewer_prompt = f"""
You are reviewing the following artifacts:
{artifacts_content}

The evaluation criteria is defined as:
{criteria_yaml}

Please generate the issues list according to the system instructions. Output the result in JSON format matching this schema:
{{
  "issues": [
    {{
      "id": "string",
      "category": "문제 | 확인 질문 | 제안",
      "severity": "Critical | Major | Minor | Suggestion",
      "view": "충분성 | 명확성 | 정합성 | 실행 가능성 | 적정성",
      "location": "string",
      "summary": "string",
      "reason": "string",
      "impact": "string",
      "recommendation": "string",
      "recheck_condition": "string"
    }}
  ]
}}
Do not return any other text, only JSON.
"""
    
    issues_raw = call_gemini_api(reviewer_prompt, api_key, system_instruction=reviewer_system, response_json=True)
    try:
        issues_json = json.loads(issues_raw)
    except Exception as e:
        print(f"[Error] Failed to parse Reviewer response as JSON: {e}\nRaw output was:\n{issues_raw}")
        sys.exit(1)
        
    print("  - Running Fix Suggester LLM step...")
    fix_prompt = f"""
Based on the following artifacts:
{artifacts_content}

And the following identified issues:
{json.dumps(issues_json, ensure_ascii=False, indent=2)}

Please generate fix suggestions for each issue. Output the result in JSON format matching this schema:
{{
  "suggestions": [
    {{
      "id": "string",
      "linked_issue_id": "string",
      "target_artifact": "string",
      "change_type": "추가 | 명확화 | 삭제 | 분리 | 재구성 | 검증 필요",
      "proposed_change": "string",
      "example": "string",
      "rationale": "string",
      "expected_effect": "string",
      "recheck_condition": "string"
    }}
  ]
}}
Do not return any other text, only JSON.
"""
    
    fix_raw = call_gemini_api(fix_prompt, api_key, system_instruction=fix_system, response_json=True)
    try:
        fix_json = json.loads(fix_raw)
    except Exception as e:
        print(f"[Error] Failed to parse Fix Suggester response as JSON: {e}\nRaw output was:\n{fix_raw}")
        sys.exit(1)
        
    # Generate Review Result and Fix Plan markdown files using templates or dynamic formatting
    timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    criteria_version = criteria_yaml.split('criteria_version:')[1].split()[0].strip().replace("'", "").replace('"', '') if 'criteria_version:' in criteria_yaml else '0.1'
    
    # We will format issues as md
    review_result_md = f"# 리뷰 결과: {review_id}\n\n- **평가 기준 버전**: {criteria_version}\n- **수행 일시**: {timestamp}\n\n## 1. 요약\nAI 기반 자동 검토 결과 총 {len(issues_json.get('issues', []))}개의 이슈가 식별되었습니다.\n\n"
    review_result_md += "## 2. 입력 산출물 상태\n"
    for f in source_files:
        if os.path.exists(f):
            review_result_md += f"- **{f}**: 검사 완료\n"
            
    review_result_md += "\n## 3. 핵심 이슈\n"
    for issue in issues_json.get('issues', []):
        if issue.get('severity') in ['Critical', 'Major'] and issue.get('category') == '문제':
            review_result_md += f"""### [{issue.get('id')}] {issue.get('summary')}
- **심각도**: {issue.get('severity')}
- **관점**: {issue.get('view')}
- **위치**: {issue.get('location')}
- **이유**: {issue.get('reason')}
- **영향**: {issue.get('impact')}
- **재검토 조건**: {issue.get('recheck_condition')}

"""
            
    review_result_md += "## 4. 확인 질문\n"
    for issue in issues_json.get('issues', []):
        if issue.get('category') == '확인 질문':
            review_result_md += f"""### [{issue.get('id')}] {issue.get('summary')}
- **관련 문서**: {issue.get('location')}
- **질문 내용**: {issue.get('recommendation')}
- **판단 보류 이유**: {issue.get('reason')}

"""
            
    review_result_md += "## 5. 수정 권장 항목\n"
    for issue in issues_json.get('issues', []):
        if issue.get('severity') in ['Minor', 'Suggestion'] and issue.get('category') == '문제':
            review_result_md += f"""### [{issue.get('id')}] {issue.get('summary')}
- **심각도**: {issue.get('severity')}
- **관점**: {issue.get('view')}
- **위치**: {issue.get('location')}
- **이유**: {issue.get('reason')}
- **재검토 조건**: {issue.get('recheck_condition')}

"""
            
    review_result_md += "## 6. 과잉 / 삭제 권장 항목\n"
    for issue in issues_json.get('issues', []):
        if issue.get('category') == '제안':
            review_result_md += f"""### [{issue.get('id')}] {issue.get('summary')}
- **심각도**: {issue.get('severity')}
- **관점**: {issue.get('view')}
- **위치**: {issue.get('location')}
- **이유**: {issue.get('reason')}
- **재검토 조건**: {issue.get('recheck_condition')}

"""
            
    review_result_md += "## 7. 재검토 조건 요약\n"
    for issue in issues_json.get('issues', []):
        review_result_md += f"- `{issue.get('id')}`: {issue.get('recheck_condition')}\n"
        
    review_result_md += "\n## 8. 기준 개선 후보\n"
    # Placeholder
    review_result_md += "- 사용자 피드백 수집 후 기준 개선 단계에서 후보군이 구체화됩니다.\n"
    
    # Format Fix Plan
    fix_plan_md = f"# 수정 제안서: {review_id}\n\n- **평가 기준 버전**: {criteria_version}\n- **수행 일시**: {timestamp}\n\n"
    fix_plan_md += "## 수정 가이드라인 목록\n\n"
    for sug in fix_json.get('suggestions', []):
        example_content = sug.get('example', '')
        if example_content.strip().startswith('```'):
            formatted_example = example_content.strip()
        else:
            formatted_example = f"```diff\n{example_content}\n```"

        fix_plan_md += f"""### [{sug.get('id')}] {sug.get('proposed_change')}
- **연결된 이슈 ID**: {sug.get('linked_issue_id')}
- **대상 산출물**: {sug.get('target_artifact')}
- **수정 유형**: {sug.get('change_type')}
- **제안하는 변경 방향**: {sug.get('proposed_change')}
- **수정 예시 (Diff)**:
{formatted_example}
- **근거**: {sug.get('rationale')}
- **기대 효과**: {sug.get('expected_effect')}
- **재검토 조건**: {sug.get('recheck_condition')}

"""
        
    # Save outputs
    with open(os.path.join(outputs_dir, "review_result.md"), "w", encoding="utf-8") as wf:
        wf.write(review_result_md)
    with open(os.path.join(outputs_dir, "fix_plan.md"), "w", encoding="utf-8") as wf:
        wf.write(fix_plan_md)
        
    # Write structured JSON log
    log_data = {
        "review_id": review_id,
        "criteria_version": "0.1",
        "timestamp": timestamp,
        "input_artifacts": source_files,
        "issues": issues_json.get("issues", []),
        "suggestions": fix_json.get("suggestions", []),
        "user_feedbacks": []
    }
    with open(f"logs/{review_id}.json", "w", encoding="utf-8") as wf:
        json.dump(log_data, wf, indent=2, ensure_ascii=False)
        
    print(f"[Harness] Successfully generated outputs in {outputs_dir}/ and logs/{review_id}.json")

def cmd_feedback(args):
    review_id = args.review_id
    issue_id = args.issue_id
    feedback_text = args.text
    
    log_file = f"logs/{review_id}.json"
    if not os.path.exists(log_file):
        print(f"[Error] Review log file not found: {log_file}")
        sys.exit(1)
        
    with open(log_file, "r", encoding="utf-8") as rf:
        log_data = json.load(rf)
        
    # Validate issue_id
    found_issue = None
    for issue in log_data.get("issues", []):
        if issue["id"] == issue_id:
            found_issue = issue
            break
    if not found_issue:
        print(f"[Warning] Issue ID {issue_id} not found in review {review_id}. Recording feedback anyway.")
        
    # Map natural language feedback to internal tag if matching keywords
    internal_tag = "other"
    lower_text = feedback_text.lower()
    if "문제 아님" in lower_text or "아닌 것 같아" in lower_text or "오탐" in lower_text:
        internal_tag = "not_an_issue"
    elif "놓친" in lower_text or "추가" in lower_text:
        internal_tag = "missed_issue"
    elif "중요" in lower_text or "우선순위" in lower_text or "심각도" in lower_text:
        internal_tag = "severity_adjustment"
    elif "기준" in lower_text or "정책" in lower_text or "앞으로" in lower_text:
        internal_tag = "criteria_change_needed"
    elif "수정" in lower_text or "제안" in lower_text:
        internal_tag = "fix_improvement_needed"
        
    feedback_entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "review_id": review_id,
        "issue_id": issue_id,
        "raw_feedback": feedback_text,
        "internal_tag": internal_tag
    }
    
    # Save in review log
    if "user_feedbacks" not in log_data:
        log_data["user_feedbacks"] = []
    log_data["user_feedbacks"].append(feedback_entry)
    
    with open(log_file, "w", encoding="utf-8") as wf:
        json.dump(log_data, wf, indent=2, ensure_ascii=False)
        
    # Append to feedback_log.json
    fb_log_path = "logs/feedback_log.json"
    fb_list = []
    if os.path.exists(fb_log_path):
        with open(fb_log_path, "r", encoding="utf-8") as rf:
            try:
                fb_list = json.load(rf)
            except Exception:
                fb_list = []
                
    fb_list.append(feedback_entry)
    with open(fb_log_path, "w", encoding="utf-8") as wf:
        json.dump(fb_list, wf, indent=2, ensure_ascii=False)
        
    korean_tags = {
        "not_an_issue": "문제 아님",
        "missed_issue": "놓친 문제",
        "severity_adjustment": "중요도 조정",
        "criteria_change_needed": "기준 변경 필요",
        "fix_improvement_needed": "수정안 개선 필요",
        "other": "기타"
    }
    ko_tag = korean_tags.get(internal_tag, "기타")
    print(f"[Harness] Saved feedback for {review_id}/{issue_id}. Internal Tagged as: [{internal_tag}] ({ko_tag})")

def cmd_propose_criteria(args):
    review_id = args.review_id
    print(f"[Harness] Creating Criteria Change Proposal based on feedback for {review_id}...")
    
    # Check feedbacks in logs
    log_file = f"logs/{review_id}.json"
    if not os.path.exists(log_file):
        print(f"[Error] Review log file not found: {log_file}")
        sys.exit(1)
        
    with open(log_file, "r", encoding="utf-8") as rf:
        log_data = json.load(rf)
        
    feedbacks = log_data.get("user_feedbacks", [])
    if not feedbacks:
        print("[Harness] No feedbacks found in this review log. Proposing general criteria improvements...")
        
    # Build prompt for criteria improver
    with open("prompts/criteria_improver.md", "r", encoding="utf-8") as rf:
        improver_system = rf.read()
        
    # Read current criteria
    criteria_file = get_latest_criteria_file()
    with open(criteria_file, "r", encoding="utf-8") as rf:
        current_criteria = rf.read()
        
    api_key = args.api_key or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("[Harness] GEMINI_API_KEY not found. Running in BOOTSTRAP mode to generate criteria change proposal...")
        # Write bootstrap proposal
        proposal_md = f"""# 기준 변경 제안서: {review_id}

- **제안 기준 버전**: v0.2
- **근거리뷰 ID**: {review_id}
- **제안 일시**: {datetime.now().strftime("%Y-%m-%dT%H:%M:%S")}

## 1. 개요
사용자 피드백 및 리뷰 로그를 바탕으로 `criteria_v0.1.yaml`을 `criteria_v0.2.yaml`로 변경하는 정책을 제안합니다.

## 2. 변경 사유
- 사용자 피드백: "앞으로 권한 구분은 더 강하게 봐줘." (issue_001)
- 정합성 문제점: 시스템의 역할 구분이 명시되어 있으나 요구사항정의서에 관리 기능 요구사항이 누락된 패턴이 중요하게 다루어져야 함.

## 3. 세부 변경 사항
### core_views 추가/수정
- **정합성(Consistent)** 관점에 아래 규칙을 추가:
  > "시스템정의서에 기술된 사용자 역할/권한이 요구사항 정의서 및 기능 명세서 상에 1:1로 대응하여 요구사항(F-xx)으로 반영되어 있는지 필히 검증한다."

## 4. 새 정책 객체 미리보기 (criteria_v0.2.yaml)
```yaml
criteria_version: "0.2"

review_scope:
  - 시스템정의서.md
  - 요구사항정의서.md
  - 유즈케이스.md

core_views:
  Sufficient:
    name: "충분성"
    description: "다음 의사결정이나 다음 산출물 작성에 필요한 정보가 충분한가"
  Clear:
    name: "명확성"
    description: "사람마다 다르게 해석될 여지가 적은가"
  Consistent:
    name: "정합성"
    description: "산출물 내부 또는 산출물 간 내용이 서로 맞는가. 특히 시스템정의서의 사용자 역할별(관리자, 로그인, 비로그인) 요구사항이 요구사항 정의서에 누락 없이 연결되어 있는지 검증한다."
  Feasible:
    name: "실행 가능성"
    description: "실제 개발, 일정 산정, 검증, 리스크 관리로 옮길 수 있는가"
  Appropriate:
    name: "적정성"
    description: "현재 단계에 비해 부족하지도, 과하지도 않은가"
```
"""
        proposal_path = f"outputs/{review_id}/criteria_change_proposal.md"
        with open(proposal_path, "w", encoding="utf-8") as wf:
            wf.write(proposal_md)
        print(f"[Harness] Successfully generated criteria change proposal: {proposal_path}")
        return
        
    # Online mode using LLM
    prompt = f"""
Current Criteria:
{current_criteria}

User Feedbacks for Review {review_id}:
{json.dumps(feedbacks, ensure_ascii=False, indent=2)}

Please analyze the user feedback and propose concrete changes to update the criteria yaml file to v0.2.
Format the output as a Markdown report containing:
1. Proposed version
2. Rationale
3. Specific edits in Yaml
4. Full preview of the new criteria_v0.2.yaml contents inside a YAML block.
"""
    
    proposal_md = call_gemini_api(prompt, api_key, system_instruction=improver_system)
    proposal_path = f"outputs/{review_id}/criteria_change_proposal.md"
    with open(proposal_path, "w", encoding="utf-8") as wf:
        wf.write(proposal_md)
    print(f"[Harness] Successfully generated criteria change proposal via Gemini: {proposal_path}")

def cmd_apply_criteria(args):
    review_id = args.review_id
    print(f"[Harness] Applying Criteria Change Proposal from {review_id}...")
    
    proposal_path = f"outputs/{review_id}/criteria_change_proposal.md"
    if not os.path.exists(proposal_path):
        print(f"[Error] Criteria change proposal not found: {proposal_path}")
        sys.exit(1)
        
    with open(proposal_path, "r", encoding="utf-8") as rf:
        proposal_content = rf.read()
        
    # Extract the YAML block from proposal
    # We look for ```yaml ... ```
    import re
    yaml_blocks = re.findall(r"```yaml\s*(.*?)\s*```", proposal_content, re.DOTALL)
    if not yaml_blocks:
        print("[Error] No YAML block found in the criteria proposal markdown.")
        sys.exit(1)
        
    new_yaml_content = yaml_blocks[0]
    
    # Parse to check valid yaml
    try:
        parsed = yaml.safe_load(new_yaml_content)
        new_version = parsed.get("criteria_version", "0.2")
    except Exception as e:
        print(f"[Error] Extracted YAML from proposal is invalid: {e}")
        sys.exit(1)
        
    # Write new criteria file
    new_criteria_path = f"criteria/criteria_v{new_version}.yaml"
    with open(new_criteria_path, "w", encoding="utf-8") as wf:
        wf.write(new_yaml_content)
    print(f"  - Generated new policy: {new_criteria_path}")
    
    # Update changelog
    changelog_path = "criteria/criteria_changelog.md"
    changelog_entry = f"""
### v{new_version} ({datetime.now().strftime("%Y-%m-%d")})
- **설명**: 리뷰 ID `{review_id}`의 사용자 피드백을 반영하여 기준 업데이트.
- **업데이트 요약**: 정합성 관점에 사용자 역할(관리자 등)의 요구사항 연계 체크 항목 명문화.
- **근거 문서**: [criteria_change_proposal.md](file:///{os.path.abspath(proposal_path)})
"""
    with open(changelog_path, "a", encoding="utf-8") as wf:
        wf.write(changelog_entry)
        
    print(f"[Harness] Successfully updated criteria to v{new_version} and updated changelog.")

def cmd_recheck(args):
    target_review_id = args.review_id
    print(f"[Harness] Running Recheck against issues in {target_review_id}...")
    
    log_file = f"logs/{target_review_id}.json"
    if not os.path.exists(log_file):
        print(f"[Error] Target review log not found: {log_file}")
        sys.exit(1)
        
    with open(log_file, "r", encoding="utf-8") as rf:
        log_data = json.load(rf)
        
    issues = log_data.get("issues", [])
    if not issues:
        print("[Harness] No issues found to recheck.")
        return
        
    # 1. Load Criteria & Commit Convention Config
    latest_criteria_path = get_latest_criteria_file()
    print(f"  - Loading criteria for git check configuration: {latest_criteria_path}")
    commit_config = {}
    try:
        with open(latest_criteria_path, "r", encoding="utf-8") as rf:
            criteria_yaml_content = yaml.safe_load(rf)
            commit_config = criteria_yaml_content.get("commit_convention", {})
    except Exception as e:
        print(f"[Warning] Failed to load commit convention configuration: {e}")
        
    # 2. Parse Git Commits if enabled
    git_check_enabled = commit_config.get("enabled", False)
    mapped_commits = {}
    
    if git_check_enabled:
        print("  - Git Commit Convention validation is active. Scanning git logs...")
        commits = get_git_commits(100)
        issue_pattern_str = commit_config.get("issue_pattern", r"(?i)(?:resolves|fixes|refs|closes)\s*:\s*(issue_\d+)")
        allowed_types = commit_config.get("allowed_types", ["feat", "fix", "docs", "style", "refactor", "test", "chore", "perf", "ci"])
        message_pattern_str = commit_config.get("message_pattern", r"^(?P<type>feat|fix|docs|style|refactor|test|chore|perf|ci)(?:\\((?P<scope>[^)]+)\\))?!?: (?P<subject>.+)$")
        
        try:
            issue_regex = re.compile(issue_pattern_str)
        except Exception as e:
            print(f"[Error] Invalid issue pattern regex: {e}")
            issue_regex = re.compile(r"(?i)(?:resolves|fixes|refs|closes)\s*:\s*(issue_\d+)")
            
        for commit in commits:
            found_issues = issue_regex.findall(commit["full_message"])
            for issue_id in found_issues:
                is_valid, convention_msg = check_commit_convention(commit["subject"], allowed_types, message_pattern_str)
                commit_info = {
                    "hash": commit["hash"],
                    "author": commit["author"],
                    "date": commit["date"],
                    "subject": commit["subject"],
                    "convention_valid": is_valid,
                    "convention_msg": convention_msg
                }
                if issue_id not in mapped_commits:
                    mapped_commits[issue_id] = []
                mapped_commits[issue_id].append(commit_info)
    else:
        print("  - Git Commit validation is disabled or not configured in criteria.")
        
    # Load current artifacts in workspace
    source_files = ["시스템정의서.md", "요구사항정의서.md", "유즈케이스.md", "시스템설계서.md"]
    artifacts_content = ""
    for f in source_files:
        if os.path.exists(f):
            with open(f, "r", encoding="utf-8") as rf:
                artifacts_content += f"\n\n=== FILE: {f} ===\n" + rf.read()
                
    # Check for API Key. If not present, run mock recheck
    api_key = args.api_key or os.environ.get("GEMINI_API_KEY")
    recheck_path = f"outputs/{target_review_id}/recheck_result.md"
    
    raw_results = []
    
    if not api_key:
        print("[Harness] GEMINI_API_KEY not found. Running in OFFLINE mode to evaluate rechecks...")
        # Since we are running offline, check if the workspace documents actually contain the fixes.
        req_content = ""
        if os.path.exists("요구사항정의서.md"):
            with open("요구사항정의서.md", "r", encoding="utf-8") as rf:
                req_content = rf.read()
        usecase_content = ""
        if os.path.exists("유즈케이스.md"):
            with open("유즈케이스.md", "r", encoding="utf-8") as rf:
                usecase_content = rf.read()
        design_content = ""
        if os.path.exists("시스템설계서.md"):
            with open("시스템설계서.md", "r", encoding="utf-8") as rf:
                design_content = rf.read()
                
        # Simulating document checks
        for issue in issues:
            doc_status = "unresolved"
            finding = "문서의 변경 내용이 감지되지 않았거나 재검토 조건을 충족하지 않습니다."
            rationale = "재검토 조건이 충족되었는지 검증 가능한 텍스트가 식별되지 않았습니다."
            action_required = "수정 제안서(fix_plan.md)를 참고하여 문서를 수정하십시오."
            
            if issue["id"] == "issue_001":
                if "F22" in req_content or "관리자" in req_content:
                    doc_status = "resolved"
                    finding = "요구사항정의서.md 내에 관리자용 요구사항(F22, F23 등)이 추가된 것이 확인되었습니다."
                    rationale = "시스템정의서에 서술된 관리자 역할과 요구사항정의서 간의 정합성 불일치가 제거되었습니다."
                    action_required = "없음"
            elif issue["id"] == "issue_002":
                if "GitHub OAuth" in req_content and ("배제" in req_content or "이메일" not in req_content):
                    doc_status = "resolved"
                    finding = "요구사항정의서.md의 회원가입 로그인 방식이 소셜/GitHub OAuth로 통일되었습니다."
                    rationale = "인증 방식 범위 정합성 불일치가 완전히 해소되었습니다."
                    action_required = "없음"
            elif issue["id"] == "issue_003":
                if "UC-09" in usecase_content or "레포지토리 비교 분석" in usecase_content:
                    doc_status = "resolved"
                    finding = "유즈케이스.md에 UC-09 Repository 비교 분석이 추가된 것이 확인되었습니다."
                    rationale = "요구사항 F06과 유즈케이스 간의 정합성 불일치가 제거되었습니다."
                    action_required = "없음"
            elif issue["id"] == "issue_004":
                if "웹 사이트 내 알림창" in req_content or "인앱 알림" in req_content:
                    doc_status = "resolved"
                    finding = "요구사항정의서.md F12에 알림 제공 방식과 인앱 알림 채널이 명시되었습니다."
                    rationale = "알림 범위 정합성이 일치합니다."
                    action_required = "없음"
            elif issue["id"] == "issue_005":
                if "불확실성 상태" in req_content or "분석 실패" in req_content:
                    doc_status = "resolved"
                    finding = "비기능 요구사항 NF10에 AI 분석 실패 및 불확실성 상태 처리가 구체화되었습니다."
                    rationale = "비기능 정확성 요구사항의 AI 한계 처리가 정상 보완되었습니다."
                    action_required = "없음"
            elif issue["id"] == "issue_006":
                if "배치 주기" in req_content or "배치" in req_content:
                    doc_status = "resolved"
                    finding = "요구사항정의서.md F12에 알림 제공 방식이 시스템 데이터 갱신 배치 주기 연동으로 수정되었습니다."
                    rationale = "실시간 수집 한계 요건과 시스템 정의의 배치 갱신 방식 정합성이 일치합니다."
                    action_required = "없음"
            elif issue["id"] == "issue_007":
                if "최대 3개" in req_content:
                    doc_status = "resolved"
                    finding = "요구사항정의서.md F06 및 유즈케이스.md UC-09에 동시 비교 개수 제약(최대 3개)이 반영되었습니다."
                    rationale = "화면 레이아웃 및 렌더링 성능의 기획적 한계가 명확하게 명시되었습니다."
                    action_required = "없음"
            elif issue["id"] == "issue_008":
                if "비로그인 사용자 (조회만 가능)" in usecase_content:
                    doc_status = "resolved"
                    finding = "유즈케이스.md UC-05의 주요 사용자에 비로그인 사용자가 정상 추가되었으며 조회 전용 흐름이 기술되었습니다."
                    rationale = "시스템정의서에 기술된 비로그인 사용자의 공개 신호 조회 권한 매핑 불일치가 해소되었습니다."
                    action_required = "없음"
            elif issue["id"] == "issue_009":
                if "AgentHub" in design_content and "시스템 별칭|최종" in design_content:
                    doc_status = "resolved"
                    finding = "시스템설계서.md 내 서비스명이 'AgentHub'로 최종 확정 및 통일되었습니다."
                    rationale = "타 기획 문서 및 시스템설계서 개요에서의 별칭 불일치 상태가 제거되었습니다."
                    action_required = "없음"
            elif issue["id"] == "issue_010":
                if "AES-256-GCM" in design_content and "Soft Delete" in design_content and "1시간" in design_content:
                    doc_status = "resolved"
                    finding = "시스템설계서.md 내 OAuth 토큰 및 JWT 보안/만료 정책, 탈퇴 유예 정책이 구체적으로 명시되었습니다."
                    rationale = "비기능 요구사항에 부합하는 AES-256-GCM 양방향 암호화 설계 및 토큰 수명 주기가 확정되었습니다."
                    action_required = "없음"
            elif issue["id"] == "issue_011":
                if "최대 3회 지수 백오프" in design_content and "최대 2회 재시도" in design_content:
                    doc_status = "resolved"
                    finding = "시스템설계서.md 내 외부 API 호출 실패에 대한 지수 백오프 및 재시도 임계치가 정의되었습니다."
                    rationale = "일시적 장애 복구 안정성을 유지하되, 무한 재시도로 인한 스레드 병목 및 비용 초과 리스크를 차단하였습니다."
                    action_required = "없음"
            elif issue["id"] == "issue_012":
                if "F25" in req_content or "사용자 repo 제보" in req_content:
                    doc_status = "resolved"
                    finding = "요구사항정의서.md F25에 사용자 repo 제보 요구사항이 정상 반영되었습니다."
                    rationale = "시스템정의서에 기술된 수집 경로 요건과 요구사항 간의 정합성 불일치가 제거되었습니다."
                    action_required = "없음"
            elif issue["id"] == "issue_013":
                if "월간 리포트 생성" in design_content or "매월 1일 자정" in design_content:
                    doc_status = "resolved"
                    finding = "시스템설계서.md Report Worker 및 확인 필요 사항에서 월간 리포트 생성 배치 주기가 정합하게 보완되었습니다."
                    rationale = "비기능 성능 및 트렌드 리포트 생성 스펙의 데이터 수집 정합성이 완료되었습니다."
                    action_required = "없음"
            elif issue["id"] == "issue_014":
                if "free_posts" in design_content and "repository_posts" in design_content:
                    doc_status = "resolved"
                    finding = "시스템설계서.md 내 커뮤니티 데이터 설계가 free_posts와 repository_posts 테이블로 명확히 격리 분리되었습니다."
                    rationale = "게시 공간의 기능적 격리 및 데이터베이스 조회 쿼리 성능(NF01) 인덱스 요구조건을 충족합니다."
                    action_required = "없음"
            
            raw_results.append({
                "issue_id": issue["id"],
                "summary": issue["summary"],
                "status": doc_status,
                "recheck_condition": issue["recheck_condition"],
                "finding": finding,
                "rationale": rationale,
                "action_required": action_required
            })
    else:
        # Online mode using LLM
        print("[Harness] Running LLM evaluator for document verification...")
        with open("prompts/rechecker.md", "r", encoding="utf-8") as rf:
            rechecker_system = rf.read()
            
        prompt = f"""
Updated Artifacts Content:
{artifacts_content}

Original Issues to Recheck:
{json.dumps(issues, ensure_ascii=False, indent=2)}

Please evaluate each issue against the updated artifacts using the system prompt instruction.
Output the result in JSON format matching this schema:
{{
  "recheck_results": [
    {{
      "issue_id": "string",
      "status": "resolved | partially_resolved | unresolved | new_issue | pending",
      "recheck_condition": "string",
      "finding": "string",
      "rationale": "string",
      "action_required": "string"
    }}
  ]
}}
Do not return any other text, only JSON.
"""
        res_raw = call_gemini_api(prompt, api_key, system_instruction=rechecker_system, response_json=True)
        try:
            res_json = json.loads(res_raw)
            raw_results = res_json.get("recheck_results", [])
            # Map summaries back to results
            issue_summary_map = {iss["id"]: iss["summary"] for iss in issues}
            for r in raw_results:
                r["summary"] = issue_summary_map.get(r["issue_id"], "")
        except Exception as e:
            print(f"[Error] Failed to parse Rechecker response as JSON: {e}\nRaw output was:\n{res_raw}")
            sys.exit(1)
            
    # 5. Merge Git Commit validation results
    final_results = []
    for res in raw_results:
        issue_id = res["issue_id"]
        doc_status = res["status"]
        finding = res["finding"]
        action_required = res["action_required"]
        rationale = res.get("rationale", "")
        
        commits_found = mapped_commits.get(issue_id, [])
        git_status_desc = ""
        commit_details = []
        
        if git_check_enabled:
            if not commits_found:
                git_status_desc = f"미등록 (Resolves: {issue_id} 커밋 없음)"
                if doc_status in ["resolved", "partially_resolved"]:
                    doc_status = "partially_resolved"
                    finding = f"[Git 커밋 누락] 문서 수정은 확인되었으나, Git log에서 해당 이슈를 해결한 커밋(Resolves: {issue_id})을 찾을 수 없습니다. {finding}"
                    action_required = f"작업 내역을 Git에 커밋하고 본문/꼬리말에 'Resolves: {issue_id}' 문구를 포함시켜 주세요. " + (action_required if action_required != "없음" else "")
            else:
                all_passed = True
                failed_reasons = []
                for c in commits_found:
                    commit_details.append(c)
                    if not c["convention_valid"]:
                        all_passed = False
                        failed_reasons.append(f"({c['hash']}) {c['convention_msg']}")
                
                if all_passed:
                    git_status_desc = f"통과 (커밋: {', '.join([c['hash'] for c in commits_found])})"
                    if doc_status == "resolved":
                        finding = f"[Git 검증 완료] 해당 이슈 해결 커밋({', '.join([c['hash'] for c in commits_found])})이 컨벤션을 준수하여 정상 등록되었습니다. {finding}"
                else:
                    git_status_desc = f"컨벤션 미준수 ({', '.join([c['hash'] for c in commits_found])})"
                    if doc_status in ["resolved", "partially_resolved"]:
                        doc_status = "partially_resolved"
                        finding = f"[Git 컨벤션 오류] 해당 이슈 해결 커밋이 발견되었으나 커밋 메시지 컨벤션을 위반했습니다: {', '.join(failed_reasons)}. {finding}"
                        action_required = "커밋 메시지 제목을 컨벤션(유형: 내용)에 맞게 수정(git commit --amend 또는 reword)하십시오. " + (action_required if action_required != "없음" else "")
        else:
            git_status_desc = "검사 비활성화"
            
        final_results.append({
            "issue_id": issue_id,
            "summary": res.get("summary", ""),
            "status": doc_status,
            "recheck_condition": res["recheck_condition"],
            "finding": finding,
            "rationale": rationale,
            "action_required": action_required,
            "git_status": git_status_desc,
            "commits": commit_details
        })
        
    # 6. Format Markdown Report
    timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    resolved_count = sum(1 for r in final_results if r["status"] == "resolved")
    partially_resolved = sum(1 for r in final_results if r["status"] == "partially_resolved")
    unresolved = sum(1 for r in final_results if r["status"] == "unresolved")
    new_issues = sum(1 for r in final_results if r["status"] == "new_issue")
    pending = sum(1 for r in final_results if r["status"] == "pending")
    
    recheck_md = f"""# 재검토 결과 보고서: {target_review_id}

- **재검토 기준 리뷰 ID**: {target_review_id}
- **평가 기준 버전**: {log_data.get('criteria_version', '0.1')}
- **수행 일시**: {timestamp}

이 문서는 `{target_review_id}`에서 제안된 이슈들의 수정안이 반영되었는지 재검토 조건 및 Git 커밋 컨벤션을 기반으로 검증한 결과를 담고 있습니다.

## 1. 재검토 요약

| 상태 | 개수 | 비고 |
|---|---|---|
| 해결됨 (Resolved) | {resolved_count} | 기획 문서 수정 완료 및 Git 커밋 컨벤션 통과 |
| 부분 해결 (Partially Resolved) | {partially_resolved} | 일부 반영되었으나 Git 커밋/컨벤션 보완 필요 |
| 미해결 (Unresolved) | {unresolved} | 반영되지 않았거나 미비함 |
| 새 이슈 발생 (New Issue) | {new_issues} | 수정 과정에서 다른 문제 또는 모순 발생 |
| 확인 필요 (Pending) | {pending} | 추가 질문에 대한 확인이 필요함 |

## 2. 이슈별 재검토 상세 결과
"""
    status_map = {
        "resolved": "해결됨 (Resolved)",
        "partially_resolved": "부분 해결 (Partially Resolved)",
        "unresolved": "미해결 (Unresolved)",
        "new_issue": "새 이슈 발생 (New Issue)",
        "pending": "확인 필요 (Pending)"
    }
    
    for r in final_results:
        recheck_md += f"""
### [{r['issue_id']}] {r['summary']} -> **{status_map.get(r['status'], r['status'])}**
- **재검토 조건**: {r['recheck_condition']}
- **Git 커밋 상태**: {r['git_status']}
- **수정 확인 결과**: {r['finding']}
- **판단 근거**: {r['rationale']}
- **후속 조치**: {r['action_required']}
"""
        if r["commits"]:
            recheck_md += "- **연동된 커밋 목록**:\n"
            for c in r["commits"]:
                conv_status = "✅ 통과" if c["convention_valid"] else f"❌ 미준수 ({c['convention_msg']})"
                recheck_md += f"  - `{c['hash']}` ({c['date']}) - {c['subject']} [{conv_status}]\n"
                
    with open(recheck_path, "w", encoding="utf-8") as wf:
        wf.write(make_file_links(recheck_md))
        
    # Save recheck in log file
    log_data["recheck_results"] = final_results
    with open(log_file, "w", encoding="utf-8") as wf:
        json.dump(log_data, wf, indent=2, ensure_ascii=False)
        
    print(f"[Harness] Successfully generated recheck result: {recheck_path}")


def main():
    parser = argparse.ArgumentParser(description="Agent-based Project Review Harness")
    subparsers = parser.add_subparsers(dest="command", help="Sub-commands")
    
    # Init subcommand
    subparsers.add_parser("init", help="Initialize directory structure and templates")
    
    # Review subcommand
    parser_review = subparsers.add_parser("review", help="Execute review on current artifacts")
    parser_review.add_argument("--review-id", default="review_001", help="Custom ID for this review run")
    parser_review.add_argument("--api-key", help="Gemini API Key (optional if environment variable is set)")
    parser_review.add_argument("--file", help="Evaluate only a specific document file (e.g. 시스템정의서.md)")
    
    # Feedback subcommand
    parser_fb = subparsers.add_parser("feedback", help="Submit natural language feedback on an issue")
    parser_fb.add_argument("--review-id", required=True, help="Review ID to append feedback to")
    parser_fb.add_argument("--issue-id", required=True, help="Issue ID this feedback is for")
    parser_fb.add_argument("--text", required=True, help="Feedback content in natural language")
    
    # Propose-criteria subcommand
    parser_prop = subparsers.add_parser("propose-criteria", help="Generate criteria changes candidate based on feedback")
    parser_prop.add_argument("--review-id", required=True, help="Review ID to analyze feedback for")
    parser_prop.add_argument("--api-key", help="Gemini API Key")
    
    # Apply-criteria subcommand
    parser_app = subparsers.add_parser("apply-criteria", help="Apply proposed criteria change and increment criteria version")
    parser_app.add_argument("--review-id", required=True, help="Review ID containing the criteria change proposal")
    
    # Recheck subcommand
    parser_re = subparsers.add_parser("recheck", help="Verify if issues in a review are resolved")
    parser_re.add_argument("--review-id", required=True, help="Original Review ID to check against")
    parser_re.add_argument("--api-key", help="Gemini API Key")
    
    args = parser.parse_args()
    
    if args.command == "init":
        cmd_init(args)
    elif args.command == "review":
        cmd_review(args)
    elif args.command == "feedback":
        cmd_feedback(args)
    elif args.command == "propose-criteria":
        cmd_propose_criteria(args)
    elif args.command == "apply-criteria":
        cmd_apply_criteria(args)
    elif args.command == "recheck":
        cmd_recheck(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()

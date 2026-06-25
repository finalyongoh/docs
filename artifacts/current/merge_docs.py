import os

def append_and_remove(target_file, source_file, section_title):
    with open(source_file, 'r', encoding='utf-8') as sf:
        content = sf.read()
    
    with open(target_file, 'a', encoding='utf-8') as tf:
        tf.write(f"\n\n{section_title}\n\n")
        tf.write(content)
        
    os.remove(source_file)
    print(f"Merged {source_file} into {target_file}")

# 1. 요구사항정의서 병합
req_dir = "01_요구사항_정의서"
append_and_remove(
    f"{req_dir}/요구사항정의서.md", 
    f"{req_dir}/MVP_SCOPE.md", 
    "## 5. MVP 기획 범위 및 상세"
)

# 2. 시스템 아키텍처 병합 및 이름 변경
arch_dir = "04_시스템_아키텍처"
# 먼저 시스템정의서를 시스템설계서에 합침
append_and_remove(
    f"{arch_dir}/시스템설계서.md", 
    f"{arch_dir}/시스템정의서.md", 
    "# [부록] 시스템 정의 및 상세 컨텍스트"
)
# 시스템설계서 이름을 시스템_아키텍처.md 로 변경
os.rename(f"{arch_dir}/시스템설계서.md", f"{arch_dir}/시스템_아키텍처.md")
print("Renamed 시스템설계서.md to 시스템_아키텍처.md")

# 3. 파일 이름들을 목차 양식에 완벽히 맞추기
renames = [
    ("02_Use_Case_명세/유즈케이스.md", "02_Use_Case_명세/Use_Case_다이어그램.md"),
    ("06_클래스_다이어그램/클래스다이어그램.md", "06_클래스_다이어그램/클래스_다이어그램.md"),
    ("07_ERD_DB_스키마/DB_SCHEMA.md", "07_ERD_DB_스키마/ERD_DB_스키마.md"),
    ("08_AI_에이전트_명세서/AI_ANALYSIS_SPEC.md", "08_AI_에이전트_명세서/AI_에이전트_명세서.md")
]

for old, new in renames:
    if os.path.exists(old):
        os.rename(old, new)
        print(f"Renamed {old} to {new}")

print("All merges and renames completed.")

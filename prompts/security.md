# SBOM 취약점 분석 캡스톤 정리
작성일: 2026-12-10
## 목차
1. [CycloneDX SBOM 예제](#1-cyclonedx-sbom-예제)
2. [SBOM 생성과 취약점 스캔](#2-sbom-생성과-취약점-스캔)
3. [필요한 데이터셋](#3-필요한-데이터셋)
4. [RAG 활용](#4-rag-활용)
5. [평가 방법](#5-평가-방법)
6. [프로젝트 주제와 범위](#6-프로젝트-주제와-범위)
---
## 1. CycloneDX SBOM 예제
SBOM(Software Bill of Materials)은 소프트웨어에 포함된 구성요소의 목록이다. 식품의 원재료 표에 비유할 수 있다.
아래는 Log4Shell 취약점이 있는 Java 앱을 가정한 CycloneDX 1.6 JSON 예제다.
> 직접 작성한 연습용 예제이며, 공식 스키마 검증은 거치지 않았다.
```json
{
  "$schema": "http://cyclonedx.org/schema/bom-1.6.schema.json",
  "bomFormat": "CycloneDX",
  "specVersion": "1.6",
  "serialNumber": "urn:uuid:3e671687-395b-41f5-a30f-a58921a69b79",
  "version": 1,
  "metadata": {
    "timestamp": "2026-12-10T09:00:00Z",
    "authors": [{ "name": "Capstone Team" }],
    "component": {
      "type": "application",
      "bom-ref": "capstone-app@1.0.0",
      "name": "capstone-app",
      "version": "1.0.0"
    }
  },
  "components": [
    {
      "type": "library",
      "bom-ref": "pkg:maven/org.apache.logging.log4j/log4j-core@2.14.1",
      "group": "org.apache.logging.log4j",
      "name": "log4j-core",
      "version": "2.14.1",
      "scope": "required",
      "licenses": [{ "license": { "id": "Apache-2.0" } }],
      "purl": "pkg:maven/org.apache.logging.log4j/log4j-core@2.14.1"
    },
    {
      "type": "library",
      "bom-ref": "pkg:maven/org.apache.logging.log4j/log4j-api@2.14.1",
      "group": "org.apache.logging.log4j",
      "name": "log4j-api",
      "version": "2.14.1",
      "scope": "required",
      "licenses": [{ "license": { "id": "Apache-2.0" } }],
      "purl": "pkg:maven/org.apache.logging.log4j/log4j-api@2.14.1"
    }
  ],
  "dependencies": [
    {
      "ref": "capstone-app@1.0.0",
      "dependsOn": ["pkg:maven/org.apache.logging.log4j/log4j-core@2.14.1"]
    },
    {
      "ref": "pkg:maven/org.apache.logging.log4j/log4j-core@2.14.1",
      "dependsOn": ["pkg:maven/org.apache.logging.log4j/log4j-api@2.14.1"]
    },
    {
      "ref": "pkg:maven/org.apache.logging.log4j/log4j-api@2.14.1",
      "dependsOn": []
    }
  ],
  "vulnerabilities": [
    {
      "id": "CVE-2021-44228",
      "source": {
        "name": "NVD",
        "url": "https://nvd.nist.gov/vuln/detail/CVE-2021-44228"
      },
      "ratings": [
        {
          "score": 10.0,
          "severity": "critical",
          "method": "CVSSv31",
          "vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H"
        }
      ],
      "cwes": [20, 400, 502, 917],
      "description": "Log4Shell: JNDI 조회를 통한 원격 코드 실행",
      "recommendation": "log4j-core 2.17.1 이상으로 업그레이드",
      "analysis": {
        "state": "exploitable",
        "response": ["update"],
        "detail": "사용자 입력이 로그에 기록되므로 영향을 받음"
      },
      "affects": [
        { "ref": "pkg:maven/org.apache.logging.log4j/log4j-core@2.14.1" }
      ]
    }
  ]
}
```
### 구조
| 항목 | 의미 |
|---|---|
| `bomFormat`, `specVersion` | 최상위 필수 필드 |
| `metadata` | SBOM의 대상, 작성자, 생성 시각 |
| `components` | 포함된 라이브러리 목록 (`type`, `name` 필수) |
| `purl` | 패키지 고유 식별자로, 취약점 DB와 매칭할 때 핵심 |
| `bom-ref` | 문서 안에서 서로를 참조하는 ID |
| `dependencies` | 의존성 그래프 (앱 → log4j-core → log4j-api) |
| `vulnerabilities` | 취약점 정보(선택) |
| `analysis` | 실제로 영향이 있는지에 대한 판단(VEX) |
- **전이 의존성:** `log4j-api`처럼 직접 추가하지 않았지만 딸려 온 라이브러리. 이런 숨은 구성요소까지 드러내는 것이 SBOM의 주된 목적이다.
- **버전 선택:** CycloneDX 1.7도 나와 있지만, 도구 호환성을 생각하면 1.6으로 시작하는 편이 안전하다.
---
## 2. SBOM 생성과 취약점 스캔
```text
내 프로젝트 → Syft → bom.json → Grype → 취약점 목록
             (목록 작성) (목록 검사)
```
Syft, Grype, CycloneDX CLI는 별도로 설치해야 한다.
**SBOM 생성 (Syft)**
```powershell
syft dir:. -o cyclonedx-json=bom.json
```
**취약점 스캔 (Grype)**
```powershell
grype sbom:bom.json
```
**형식 검증 (CycloneDX CLI)**
```powershell
cyclonedx validate --input-file bom.json
```
**Docker로 Grype 실행 (Grype 설치 불필요)**
```powershell
docker run --rm -v "${PWD}:/work" anchore/grype sbom:/work/bom.json
```
### Grype의 동작 방식
1. `bom.json`에서 라이브러리 이름과 버전(`purl`)을 읽는다.
2. 내려받아 둔 취약점 DB와 대조한다.
3. 일치하는 취약점을 표로 출력한다.
출력 예시(이해를 돕기 위한 것으로, 실제 결과와 열 구성은 다를 수 있음):
```text
NAME INSTALLED FIXED-IN TYPE VULNERABILITY SEVERITY
log4j-core 2.14.1 2.15.0 java-archive GHSA-jfh8-c2jp-5v3q Critical
```
`GHSA-jfh8-c2jp-5v3q`는 CVE-2021-44228(Log4Shell)의 GitHub 식별 번호다.
### 헷갈리기 쉬운 점
- **소스 코드를 검사하는 것이 아니다.** 직접 짠 코드의 버그는 찾지 못하고, 사용한 라이브러리의 알려진 취약점만 찾는다.
- **`vulnerabilities` 항목은 없어도 된다.** Grype는 `components` 목록을 보고 스스로 취약점을 찾는다.
- **실제 프로젝트에서는 SBOM을 손으로 쓰지 않는다.** Syft 같은 도구로 생성한다.
---
## 3. 필요한 데이터셋
모델을 직접 학습시키지 않는다면 학습용 데이터셋은 필요 없다. 조회하고 검색할 데이터만 있으면 된다.
| 용도 | 데이터 | 내용 |
|---|---|---|
| 분석 대상 | 직접 생성한 SBOM | OWASP Juice Shop, WebGoat 등을 Syft로 분석 |
| 취약점 매칭 | OSV.dev | `purl`로 바로 조회 가능, 무료 API |
| 상세 정보 | NVD, GitHub Advisory DB | 설명, CVSS 점수, 수정 버전 |
| 우선순위 | CISA KEV | 실제 공격에 악용된 취약점 목록 |
| 우선순위 | EPSS | 30일 안에 악용될 확률 예측값 |
| 배경지식 | CWE | 취약점 유형별 원인과 완화 방법 |
처음에는 **SBOM, OSV, KEV, EPSS**만으로 충분하다.
**OSV 조회 예시 (설치 불필요)**
```powershell
(Invoke-RestMethod -Method Post -Uri "https://api.osv.dev/v1/query" -ContentType "application/json" -Body '{"package":{"purl":"pkg:maven/org.apache.logging.log4j/log4j-core@2.14.1"}}').vulns | Select-Object id, summary
```
---
## 4. RAG 활용
RAG는 관련 문서를 먼저 검색한 뒤, 그 내용을 근거로 LLM이 답하게 하는 방식이다.
**원칙:** 취약점을 찾는 일은 DB 조회로 하고, RAG는 결과를 설명하고 대응책을 제안하는 데 쓴다.
| 작업 | RAG | 이유 |
|---|---|---|
| 라이브러리와 CVE 매칭 | ❌ | 버전 비교는 정확해야 하므로 DB 조회가 적합 |
| 위험 점수 계산 | ❌ | CVSS, EPSS, KEV 값으로 계산 |
| 취약점을 쉽게 설명 | ✅ | 권고문과 CWE 문서를 근거로 요약 |
| 대응 방법 제안 | ✅ | 권고문, 릴리스 노트, 마이그레이션 문서 활용 |
| 자연어 질의응답 | ✅ | "가장 먼저 고칠 것은?" 같은 질문에 답변 |
| 영향 여부(VEX) 초안 | △ | 코드 정보도 필요하고, 사람의 검토가 필수 |
매칭까지 LLM에 맡기면 없는 CVE를 지어내거나 버전 범위를 잘못 판단할 수 있다.
### 추천 구조
```text
프로젝트 → Syft → SBOM → OSV 조회 → KEV/EPSS로 우선순위 결정
                                          ↓
                              관련 문서 검색 (RAG)
                                          ↓
                              LLM: 설명 + 대응책 + 출처
```
### 검색 방식
- **CVE 번호를 아는 경우:** 번호로 문서를 직접 가져온다. 벡터 검색보다 정확하다.
- **의미로 찾아야 하는 경우:** CWE, 릴리스 노트 등은 벡터 검색을 쓴다.
---
## 5. 평가 방법
취약점 30~50개 정도를 골라 정답(수정 버전, 대응 방법)을 직접 정리한 뒤 비교한다.
- **LLM 단독과 LLM + RAG 비교:** 수정 버전 정확도, 지어낸 정보의 비율, 출처의 정확성
- **우선순위 비교:** CVSS만 쓴 순위와 KEV·EPSS를 더한 순위에서 실제 악용된 취약점이 얼마나 위에 오는지 비교
> **주의:** KEV를 순위와 정답에 모두 쓰면 결과가 부풀려진다. 정답으로 쓸 때는 순위 계산에서 뺀다.
---
## 6. 프로젝트 주제와 범위
### 주제 아이디어
- **CI 자동화:** GitHub Actions에서 SBOM을 생성하고 스캔해, 심각한 취약점이 있으면 빌드를 차단한다.
- **의존성 시각화:** `dependencies`를 그래프로 그려 취약점의 전파 경로를 보여준다.
- **SBOM 비교:** 두 버전을 비교해 추가·삭제된 라이브러리와 새로 생긴 취약점을 보고한다.
- **RAG 기반 대응책 제안:** 취약점을 쉽게 설명하고, 출처와 함께 대응 방법을 제안한다.
### 추천 범위
**언어 하나(예: npm 또는 Maven)와 대응책 제안 기능 하나**로 시작한다. 이것이 동작하면 질의응답이나 의존성 시각화를 추가한다.
---
## 참고 링크
- CycloneDX: https://cyclonedx.org
- Syft: https://github.com/anchore/syft
- Grype: https://github.com/anchore/grype
- OSV: https://osv.dev
- NVD: https://nvd.nist.gov
- GitHub Advisory Database: https://github.com/advisories
- CISA KEV: https://www.cisa.gov/known-exploited-vulnerabilities-catalog
- EPSS: https://www.first.org/epss
- CWE: https://cwe.mitre.org
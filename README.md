# 🧩 개발자 사이드 프로젝트 추천 앱
## 2025404067 박규리

Streamlit(프론트) + FastAPI(백엔드) + Docker + AWS EC2 기반 추천 웹 애플리케이션.

사용자가 **관심 분야 / 실력 / 주당 시간 / 목표**를 입력하면,
FastAPI가 규칙 기반으로 맞춤 사이드 프로젝트를 추천해 JSON으로 반환하고,
Streamlit이 그 결과를 화면에 보여준다.

```
사용자 입력 → Streamlit → FastAPI 호출 → 추천 결과(JSON) 반환 → Streamlit 화면 표시
```

# 🧩 개발자 사이드 프로젝트 추천 웹앱

Streamlit(프론트) + FastAPI(백엔드) + Docker + AWS EC2 기반 추천 웹 애플리케이션.

사용자가 **관심 분야 / 실력 / 주당 시간 / 목표**를 입력하면,
FastAPI가 규칙 기반으로 맞춤 사이드 프로젝트를 추천해 JSON으로 반환하고,
Streamlit이 그 결과를 화면에 보여준다.

```
사용자 입력 → Streamlit → FastAPI 호출 → 추천 결과(JSON) 반환 → Streamlit 화면 표시
```

## 📁 폴더 구조
```
.
├── back/                # FastAPI 백엔드
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── front/               # Streamlit 프론트엔드
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
└── .gitignore
```

## 🚀 실행 방법 (Docker)
```bash
docker compose up --build
```
- 프론트엔드(Streamlit): http://localhost:8501
- 백엔드(FastAPI) 문서: http://localhost:8000/docs

종료:
```bash
docker compose down
```

## ☁️ AWS EC2 배포
1. EC2 보안 그룹 인바운드 규칙에 **8501 포트(0.0.0.0/0)** 추가
2. EC2에 코드 clone 후 `docker compose up --build -d`
3. 브라우저에서 `http://<EC2 퍼블릭 IP>:8501` 접속

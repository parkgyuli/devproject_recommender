"""
개발자 사이드 프로젝트 아이디어 추천 API (FastAPI)
- Streamlit이 보낸 입력값을 받아 규칙 기반(rule-based)으로 프로젝트를 추천한다.
- 결과는 JSON 형태로 반환한다.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import random

app = FastAPI(title="개발자 사이드 프로젝트 추천 API", version="1.0")

# Streamlit 등 다른 출처에서의 요청 허용
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- 입력/출력 데이터 모델 ----------
class RecommendRequest(BaseModel):
    field: str   # "웹", "AI·데이터", "모바일", "게임"
    level: str   # "입문", "중급", "고급"
    hours: int   # 주당 투자 가능 시간
    goal: str    # "포트폴리오", "학습", "창업", "취미"


class ProjectIdea(BaseModel):
    title: str
    description: str
    difficulty: str
    weeks: int
    stack: List[str]


class RecommendResponse(BaseModel):
    summary: str
    fit_score: int
    ideas: List[ProjectIdea]
    tip: str


# ---------- 추천 아이디어 데이터베이스 ----------
# 각 아이디어: (제목, 설명, 최소 난이도, 기본 소요 주, 기술 스택)
IDEA_BANK = {
    "웹": [
        ("나만의 포트폴리오 사이트", "내 프로젝트와 이력을 보여주는 반응형 1페이지 사이트", "입문", 2, ["HTML", "CSS", "JavaScript"]),
        ("To-Do 리스트 앱", "할 일 추가/완료/삭제가 되는 기본 CRUD 웹앱", "입문", 2, ["React", "LocalStorage"]),
        ("실시간 채팅 앱", "WebSocket으로 여러 명이 동시에 대화하는 채팅방", "중급", 4, ["FastAPI", "WebSocket", "React"]),
        ("나만의 블로그 플랫폼", "글 작성/수정/삭제 + 로그인 인증이 되는 미니 블로그", "중급", 5, ["FastAPI", "JWT", "PostgreSQL"]),
        ("협업 칸반 보드", "드래그앤드롭 + 실시간 동기화가 되는 팀 보드", "고급", 7, ["React", "WebSocket", "Redis"]),
    ],
    "AI·데이터": [
        ("영화 데이터 시각화 대시보드", "공개 데이터로 장르·평점 트렌드를 그래프로 보여주기", "입문", 2, ["Streamlit", "Pandas", "Plotly"]),
        ("간단 감정 분석 데모", "문장을 입력하면 긍정/부정을 예측해주는 웹 데모", "입문", 3, ["Streamlit", "scikit-learn"]),
        ("문서 Q&A 챗봇 (RAG 기초)", "PDF를 올리면 그 내용으로 답해주는 챗봇", "중급", 5, ["FastAPI", "LangChain", "FAISS"]),
        ("이미지 분류 웹서비스", "사진을 올리면 종류를 맞춰주는 모델 + 웹 배포", "중급", 5, ["PyTorch", "FastAPI", "Docker"]),
        ("개인화 추천 시스템 파이프라인", "사용자 로그로 협업 필터링 추천을 학습·서빙", "고급", 8, ["Pandas", "Surprise", "FastAPI"]),
    ],
    "모바일": [
        ("습관 트래커", "매일 체크하고 연속 기록을 보여주는 앱", "입문", 3, ["Flutter", "SQLite"]),
        ("심플 메모 앱", "메모 작성·검색·태그가 되는 가벼운 앱", "입문", 2, ["Flutter", "Hive"]),
        ("운동 기록 앱", "세트/무게를 기록하고 그래프로 보여주는 앱", "중급", 5, ["Flutter", "Firebase"]),
        ("위치 기반 일기", "지도 위에 오늘의 기록을 남기는 앱", "중급", 5, ["Flutter", "Google Maps API"]),
        ("오프라인 동기화 노트", "오프라인 작성 후 온라인 시 자동 동기화", "고급", 7, ["Flutter", "Firestore", "Riverpod"]),
    ],
    "게임": [
        ("2048 클론", "숫자 합치기 퍼즐 게임 만들기", "입문", 2, ["JavaScript", "Canvas"]),
        ("텍스트 어드벤처", "선택지에 따라 스토리가 갈라지는 게임", "입문", 2, ["Python"]),
        ("2D 플랫포머", "점프하며 장애물을 피하는 횡스크롤 게임", "중급", 5, ["Unity", "C#"]),
        ("타워 디펜스", "적을 막는 타워 배치 전략 게임", "중급", 6, ["Unity", "C#"]),
        ("멀티플레이어 미니게임", "서버를 통해 여러 명이 함께 즐기는 게임", "고급", 8, ["Unity", "Photon"]),
    ],
}

LEVEL_ORDER = {"입문": 1, "중급": 2, "고급": 3}

GOAL_TIP = {
    "포트폴리오": "완성도와 README/배포가 핵심이에요. 작더라도 '끝까지 동작하는' 결과물을 만드세요.",
    "학습": "익숙하지 않은 기술 1개를 일부러 끼워 넣으면 학습 효과가 가장 큽니다.",
    "창업": "기능을 욕심내지 말고 'MVP(최소 기능)'부터 빠르게 출시해 반응을 보세요.",
    "취미": "재미가 동력이에요. 부담 없이 작게 시작해 점점 키워가세요.",
}


# ---------- 추천 로직 ----------
def calc_fit_score(level: str, hours: int) -> int:
    """주당 시간과 실력을 바탕으로 '사이드 프로젝트 적합도' 점수 계산"""
    base = {"입문": 60, "중급": 70, "고급": 75}[level]
    # 주당 시간이 많을수록 가산점 (최대 +25)
    time_bonus = min(hours * 2, 25)
    return min(base + time_bonus, 100)


def pick_ideas(field: str, level: str, hours: int) -> List[ProjectIdea]:
    """내 실력 이하의 아이디어 중에서 3개를 골라 소요 기간을 조정"""
    user_level = LEVEL_ORDER[level]
    candidates = [
        idea for idea in IDEA_BANK[field]
        if LEVEL_ORDER[idea[2]] <= user_level
    ]
    random.shuffle(candidates)
    picked = candidates[:3]

    results = []
    for title, desc, diff, base_weeks, stack in picked:
        # 주당 시간이 많으면 기간 단축, 적으면 연장
        factor = 5 / max(hours, 1)
        weeks = max(1, round(base_weeks * factor))
        results.append(ProjectIdea(
            title=title, description=desc, difficulty=diff,
            weeks=weeks, stack=stack,
        ))
    return results


@app.get("/")
def health():
    return {"status": "ok", "service": "devproject-recommender"}


@app.post("/recommend", response_model=RecommendResponse)
def recommend(req: RecommendRequest):
    score = calc_fit_score(req.level, req.hours)
    ideas = pick_ideas(req.field, req.level, req.hours)

    summary = (
        f"{req.field} 분야 / {req.level} 실력 / 주 {req.hours}시간 기준으로, "
        f"'{req.goal}' 목표에 맞는 사이드 프로젝트 {len(ideas)}개를 추천했어요."
    )
    return RecommendResponse(
        summary=summary,
        fit_score=score,
        ideas=ideas,
        tip=GOAL_TIP.get(req.goal, ""),
    )

# 샤오홍슈 크롤러 (Xiaohongshu Crawler)

샤오홍슈 플랫폼의 컨텐츠를 자동으로 크롤링하는 Python 도구입니다. Appium을 사용하여 모바일 앱을 제어하고, 이미지와 동영상 컨텐츠를 자동으로 캡처합니다.

## 🚀 주요 기능

- **자동 컨텐츠 감지**: 이미지/동영상 컨텐츠 자동 구분
- **스크린샷 자동 캡처**: 컨텐츠별 최적화된 캡처 전략
- **단축 링크 해석**: xhslink.com 단축 링크 자동 변환
- **데이터베이스 연동**: Snowflake에서 크롤링 대상 URL 자동 수집
- **결과 저장**: JSON/CSV 형태로 결과 데이터 저장

## 📋 요구사항

- Python 3.8+
- Android 디바이스 또는 에뮬레이터
- Appium 서버
- 샤오홍슈 앱 설치

## 🛠️ 설치 방법

### 1. 저장소 클론
```bash
git clone <repository-url>
cd cnmkt_scraper
```

### 2. 가상환경 설정

**Windows:**
```bash
setup.bat
```

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh
```

**수동 설정:**
```bash
# 가상환경 생성
python -m venv venv

# 가상환경 활성화
# Windows:
venv\Scripts\activate.bat
# Linux/Mac:
source venv/bin/activate

# 패키지 설치
pip install -r requirements.txt
```

## ⚙️ 설정

### 1. config.py 설정
- `GEMINI_API_KEY`: Gemini API 키 설정
- `APPIUM_HOST`, `APPIUM_PORT`: Appium 서버 설정
- `DEVICE_NAME`: Android 디바이스 이름
- 데이터베이스 연결 정보 설정

### 2. Appium 서버 실행
```bash
appium
```

### 3. Android 디바이스 연결
```bash
adb devices
```

## 🎯 사용 방법

### 1. 설정 파일의 URL로 실행
```bash
python main.py
```

### 2. 사용자 정의 URL로 실행
```bash
python main.py
# 메뉴에서 2번 선택
```

### 3. 모의 모드로 실행
```bash
python main.py --mock
```

## 📁 프로젝트 구조

```
cnmkt_scraper/
├── venv/                      # 가상환경
├── config.py                  # 설정 파일
├── xiaohongshu_crawler.py    # 메인 크롤러
├── main.py                   # 실행 스크립트
├── requirements.txt           # Python 패키지 의존성
├── setup.bat                 # Windows 설정 스크립트
├── setup.sh                  # Linux/Mac 설정 스크립트
├── .gitignore                # Git 제외 파일 목록
├── data/                     # 결과 데이터 저장
│   └── images/              # 스크린샷 저장
└── log/                      # 로그 파일
```

## 🔧 주요 설정 옵션

| 설정 | 설명 | 기본값 |
|------|------|--------|
| `EXTRACT_COMMENTS` | 댓글 수집 여부 | `True` |
| `EXTRACT_IMAGES` | 이미지 수집 여부 | `True` |
| `MAX_COMMENTS` | 최대 댓글 수 | `100` |
| `MAX_IMAGES` | 최대 이미지 수 | `20` |
| `MAX_URLS` | 한 번에 처리할 URL 수 | `183` |
| `REQUEST_DELAY` | 요청 간 대기 시간(초) | `2` |
| `SWIPE_DELAY` | 스와이프 간 대기 시간(초) | `0.5` |

## 📊 결과 데이터

### 스크린샷 파일명 형식
- `{key}_{index}.png`
- 예: `RED_2024-01-15_KOL_NAME_1.png`

### 결과 파일
- `data/interaction_results_{timestamp}.json`
- `data/interaction_results_{timestamp}.csv`

## 🚨 주의사항

1. **API 키 보안**: `config.py`에 API 키를 직접 입력하지 말고 환경변수 사용 권장
2. **디바이스 연결**: 크롤링 전 Android 디바이스가 제대로 연결되었는지 확인
3. **Appium 서버**: 크롤링 전 Appium 서버가 실행 중인지 확인
4. **로그인**: 샤오홍슈 앱에 미리 로그인되어 있어야 함

## 🐛 문제 해결

### Appium 연결 실패
```bash
# 디바이스 연결 확인
adb devices

# Appium 서버 상태 확인
# http://localhost:4723/status
```

### 패키지 설치 오류
```bash
# 가상환경 재활성화
venv\Scripts\activate.bat  # Windows
source venv/bin/activate   # Linux/Mac

# pip 업그레이드
python -m pip install --upgrade pip
```

## 📝 로그

- 로그 파일 위치: `log/xiaohongshu_crawler.log`
- 로그 레벨: INFO
- 로그 형식: `YYYY-MM-DD HH:MM:SS - LEVEL - MESSAGE`

## 🤝 기여

버그 리포트나 기능 제안은 이슈로 등록해주세요.

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.





"""
샤오홍슈 크롤러 통합 설정 파일
"""
import pandas as pd
import sqlalchemy
from urllib.parse import quote_plus
import os

# === API 키 설정 ===
GEMINI_API_KEY = ""
OPENAI_API_KEY = ""

# === 크롤링 옵션 ===
EXTRACT_COMMENTS = True    # 댓글 수집
EXTRACT_IMAGES = True      # 이미지 수집
MAX_COMMENTS = 100         # 최대 댓글 수
MAX_IMAGES = 20           # 최대 이미지 수
MAX_URLS = 183            # 한 번에 처리할 URL 수

# === Appium 설정 ===
APPIUM_HOST = "localhost"
APPIUM_PORT = 4723
DEVICE_NAME = "Android"

# === 대기 시간 (초) ===
SWIPE_DELAY = 0.5
REQUEST_DELAY = 2

# === Snowflake 데이터베이스 설정 ===
def get_engine():
    """Snowflake 연결 엔진 생성"""
    user = 'account'
    password = 'password!'
    account = 'gv28284.ap-northeast-2.aws'
    database = 'fnf'
    schema = 'os'
    warehouse = 'DEV_WH'
    role = 'PU_CHN'

    engine = sqlalchemy.create_engine(
        f'snowflake://{user}:{quote_plus(password)}@{account}/{database}/{schema}?warehouse={warehouse}&role={role}'
    )
    return engine

# === 샤오홍슈 데이터 쿼리 ===
XIAOHONGSHU_QUERY = """
select *
from os.chn_mkt
where CATEGORY = 'WP' and sesn='25FW'
and PLATFORM = 'RED'
and campaign = '25FW WP'
order by eng desc
"""

# === Douyin 데이터 쿼리 ===
DOUYIN_QUERY = """
select *
from os.chn_mkt
where CATEGORY = 'WP' and sesn='25FW'
and PLATFORM = 'DOUYIN'
order by eng desc
"""

def fetch_xiaohongshu_data():
    """샤오홍슈 데이터 가져오기"""
    try:
        engine = get_engine()
        df = pd.read_sql_query(XIAOHONGSHU_QUERY, engine)
        
        # 크롤링할 URL 딕셔너리 생성
        urls = {}
        for _, row in df.iterrows():
            key = f"{row['platform']}_{row['postdate']}_{row['kol']}"
            # data/images 폴더에 해당 키가 있는지 확인
            if not os.path.exists(f"data/images/{key}_1.png"):
                urls[key] = row['postlink']
        
        return urls
    except Exception as e:
        print(f"❌ 샤오홍슈 데이터 가져오기 실패: {e}")
        return {}

def fetch_douyin_data():
    """Douyin 데이터 가져오기"""
    try:
        engine = get_engine()
        df = pd.read_sql_query(DOUYIN_QUERY, engine)
        
        # 크롤링할 URL 딕셔너리 생성
        urls = {}
        for _, row in df.iterrows():
            key = f"{row['platform']}_{row['postdate']}_{row['kol']}"
            # data/video 폴더에 해당 키가 있는지 확인
            if not os.path.exists(f"data/video/{key}.mp4"):
                urls[key] = row['postlink']
        
        return urls
    except Exception as e:
        print(f"❌ Douyin 데이터 가져오기 실패: {e}")
        return {}

# === 기본 URL 설정 ===
# 설정 파일에서 자동으로 가져오거나 수동으로 설정
XIAOHONGSHU_URLS = fetch_xiaohongshu_data()
DOUYIN_URLS = fetch_douyin_data()

print(f"📊 샤오홍슈 URL: {len(XIAOHONGSHU_URLS)}개")
print(f"📊 Douyin URL: {len(DOUYIN_URLS)}개")

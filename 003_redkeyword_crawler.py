# 003_redkeyword_crawler.py
"""
샤오홍수 키워드 기반 크롤러
키워드로 검색하여 컨텐츠를 캡처하는 크롤러
"""

# === 필수 라이브러리 import ===
from config import *
import time
import json
import os
from datetime import datetime
from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from appium.options.android import UiAutomator2Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging

# === 로깅 설정 ===
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class RedKeywordCrawler:
    def __init__(self, mock_mode=False):
        """
        샤오홍수 키워드 크롤러 초기화
        
        Args:
            mock_mode (bool): 모의 모드 여부
        """
        self.mock_mode = mock_mode
        self.driver = None
        self.results = []
        
        # 키워드 리스트
        self.keywords = [
            "棒球帽",    # 야구모자
            "T恤",      # 티셔츠
            "卫衣",      # 후드티
            "短裤",      # 반바지
            "POLO衫",    # 폴로셔츠
            "斜挎包",    # 크로스백
            "水桶包",    # 버킷백
            "梭织裤",    # 직조바지
            "凉鞋",      # 샌들
            "泳装",      # 수영복
            "运动鞋",    # 운동화
            "涉水鞋"     # 워터슈즈
        ]
        
        logger.info(f"✅ RedKeywordCrawler 초기화 완료 (모의모드: {mock_mode})")
    
    def setup_driver(self):
        """Appium 드라이버 설정"""
        if self.mock_mode:
            logger.info(" 모의 모드: 드라이버 설정 건너뜀")
            return True
            
        try:
            options = UiAutomator2Options()
            options.platform_name = "Android"
            options.device_name = DEVICE_NAME
            options.app_package = "com.xingin.xhs"
            options.app_activity = "com.xingin.xhs.index.v2.IndexActivityV2"
            options.no_reset = True
            options.auto_grant_permissions = True
            
            self.driver = webdriver.Remote(f"http://{APPIUM_HOST}:{APPIUM_PORT}", options=options)
            logger.info("✅ Appium 드라이버 연결 성공")
            return True
            
        except Exception as e:
            logger.error(f"❌ 드라이버 설정 실패: {e}")
            return False
    
    def search_keyword(self, keyword):
        """키워드로 검색"""
        if self.mock_mode:
            logger.info(f" 모의 모드: '{keyword}' 검색")
            return True
            
        try:
            # 검색창이 이미 열려있다고 가정하고 바로 찾기
            logger.info("🔍 검색창 찾기 중...")
            
            search_input = None
            search_input_selectors = [
                "//android.widget.EditText",
                "//android.widget.EditText[@hint='搜索']",
                "//android.widget.EditText[@hint='搜索笔记、用户']", 
                "//android.widget.EditText[contains(@hint,'搜索')]",
                "//android.widget.TextView[@text='搜索']",
                "//android.widget.TextView[contains(@text,'搜索')]"
            ]
            
            for selector in search_input_selectors:
                try:
                    logger.info(f"🔍 검색창 시도 중: {selector}")
                    search_input = WebDriverWait(self.driver, 3).until(
                        EC.presence_of_element_located((AppiumBy.XPATH, selector))
                    )
                    logger.info(f"✅ 검색창 찾기 성공: {selector}")
                    break
                except Exception as e:
                    logger.info(f"❌ 검색창 실패: {selector} - {e}")
                    continue
            
            if not search_input:
                logger.error("❌ 검색창을 찾을 수 없습니다. 검색창을 미리 열어놓고 다시 시도해주세요.")
                return False
            
            # 검색어 입력 및 검색 실행
            logger.info(f"🔍 키워드 '{keyword}' 입력 중...")
            search_input.clear()
            search_input.send_keys(keyword)
            time.sleep(1)
            
            # 검색 실행 (여러 방법 시도)
            search_executed = False
            
            # 방법 1: 키보드 엔터키 (가장 안정적)
            try:
                logger.info("🔍 키보드 엔터키로 검색 시도...")
                self.driver.press_keycode(66)  # 엔터키 코드
                time.sleep(3)
                search_executed = True
                logger.info("✅ 키보드 엔터키 검색 성공")
            except Exception as e:
                logger.info(f"❌ 키보드 엔터키 검색 실패: {e}")
            
            # 방법 2: 엔터키로 검색
            if not search_executed:
                try:
                    logger.info("🔍 엔터키로 검색 시도...")
                    search_input.send_keys("\n")
                    time.sleep(3)
                    search_executed = True
                    logger.info("✅ 엔터키 검색 성공")
                except Exception as e:
                    logger.info(f"❌ 엔터키 검색 실패: {e}")
            
            # 방법 3: 검색 버튼 클릭
            if not search_executed:
                try:
                    logger.info("🔍 검색 버튼 클릭 시도...")
                    search_btn_selectors = [
                        "//android.widget.TextView[@text='搜索']",
                        "//android.widget.TextView[contains(@text,'搜索')]",
                        "//android.widget.Button[@text='搜索']",
                        "//android.widget.Button[contains(@text,'搜索')]",
                        "//android.widget.ImageView[contains(@content-desc,'搜索')]",
                        "//android.widget.ImageView[contains(@content-desc,'search')]"
                    ]
                    
                    for selector in search_btn_selectors:
                        try:
                            search_btn = WebDriverWait(self.driver, 2).until(
                                EC.element_to_be_clickable((AppiumBy.XPATH, selector))
                            )
                            search_btn.click()
                            time.sleep(3)
                            search_executed = True
                            logger.info(f"✅ 검색 버튼 클릭 성공: {selector}")
                            break
                        except:
                            continue
                            
                except Exception as e:
                    logger.info(f"❌ 검색 버튼 클릭 실패: {e}")
            
            if not search_executed:
                logger.error("❌ 검색 실행 실패")
                return False
            
            logger.info(f"✅ '{keyword}' 검색 완료")
            return True
            
        except Exception as e:
            logger.error(f"❌ '{keyword}' 검색 실패: {e}")
            return False
    
    def click_search_results(self, keyword, max_posts=10):
        """검색 결과 컨텐츠 클릭"""
        if self.mock_mode:
            logger.info(f"📱 모의 모드: '{keyword}' 검색 결과 {max_posts}개 클릭")
            return True
            
        try:
            logger.info(f"🔍 '{keyword}' 검색 결과 찾기 중...")
            
            # 검색 결과 컨텐츠 찾기 (좌표 기반 클릭)
            try:
                # 핑크색 영역 좌표 (컨텐츠 영역)
                content_area_coords = [
                    (274, 1004),  # 첫 번째 컨텐츠 중앙
                    (806, 1004),  # 두 번째 컨텐츠 중앙
                    (274, 1860),  # 세 번째 컨텐츠 중앙
                    (806, 1860),  # 네 번째 컨텐츠 중앙
                    (274, 2716),  # 다섯 번째 컨텐츠 중앙
                    (806, 2716),  # 여섯 번째 컨텐츠 중앙
                    (274, 3572),  # 일곱 번째 컨텐츠 중앙
                    (806, 3572),  # 여덟 번째 컨텐츠 중앙
                    (274, 4428),  # 아홉 번째 컨텐츠 중앙
                    (806, 4428),  # 열 번째 컨텐츠 중앙
                ]
                
                results = []
                for i, (x, y) in enumerate(content_area_coords):
                    # 좌표 기반 요소 생성 (실제로는 좌표만 저장)
                    results.append({
                        'type': 'coordinate',
                        'x': x,
                        'y': y,
                        'index': i
                    })
                
                logger.info(f"✅ 검색 결과 발견: {len(results)}개 컨텐츠 좌표")
                            
            except Exception as e:
                logger.error(f"❌ 검색 결과 찾기 실패: {e}")
                results = []
            
            # 디버깅: 현재 화면의 모든 요소 확인
            if not results:
                logger.info("🔍 디버깅: 현재 화면 요소 분석 중...")
                try:
                    all_elements = self.driver.find_elements(AppiumBy.XPATH, "//*")
                    logger.info(f"🔍 현재 화면 총 요소 개수: {len(all_elements)}")
                    
                    # 클릭 가능한 요소들 확인
                    clickable_elements = self.driver.find_elements(AppiumBy.XPATH, "//*[@clickable='true']")
                    logger.info(f"🔍 클릭 가능한 요소 개수: {len(clickable_elements)}")
                    
                    # 처음 10개 클릭 가능한 요소 정보 출력
                    for i, elem in enumerate(clickable_elements[:10]):
                        try:
                            bounds = elem.get_attribute("bounds")
                            class_name = elem.get_attribute("class")
                            logger.info(f"🔍 클릭 가능 요소 {i+1}: {class_name} - {bounds}")
                        except:
                            continue
                    
                    # 스크린샷 촬영 (디버깅용)
                    self.take_screenshot("debug_search_results")
                            
                except Exception as e:
                    logger.error(f"❌ 디버깅 실패: {e}")
            
            if not results:
                logger.warning(f"⚠️ '{keyword}' 검색 결과 없음")
                return False
            
            # 컨텐츠 클릭 (4개씩 처리 후 목록 스크롤)
            clicked_count = 0
            total_processed = 0
            
            for batch_start in range(0, max_posts, 4):  # 4개씩 배치 처리
                batch_end = min(batch_start + 4, max_posts)
                logger.info(f"📱 '{keyword}' 배치 {batch_start//4 + 1}: {batch_start+1}~{batch_end} 처리 시작")
                
                # 현재 배치의 컨텐츠 처리
                for i in range(batch_start, batch_end):
                    if i >= len(results):
                        break
                        
                    result = results[i]
                    try:
                        logger.info(f"📱 '{keyword}' 결과 {i+1}/{max_posts} 클릭 중...")
                        
                        # 좌표 기반 클릭
                        if result['type'] == 'coordinate':
                            x, y = result['x'], result['y']
                            logger.info(f"🔍 좌표 클릭: ({x}, {y})")
                            self.driver.tap([(x, y)])
                            time.sleep(3)
                        
                        # 컨텐츠 타입 감지
                        content_type = self.detect_content_type()
                        logger.info(f"📱 컨텐츠 타입: {content_type}")
                        
                        # 컨텐츠 처리
                        if content_type == "image":
                            self.process_image_content(keyword, i+1)
                        elif content_type == "video":
                            self.process_video_content(keyword, i+1)
                        else:
                            # 알 수 없는 타입도 스크린샷 촬영
                            self.take_screenshot(f"{keyword}_post{i+1}_unknown")
                        
                        # 뒤로가기
                        self.driver.back()
                        time.sleep(2)
                        
                        clicked_count += 1
                        total_processed += 1
                        logger.info(f"✅ '{keyword}' 결과 {i+1} 처리 완료")
                        
                    except Exception as e:
                        logger.error(f"❌ 결과 {i+1} 처리 실패: {e}")
                        # 뒤로가기 시도
                        try:
                            self.driver.back()
                            time.sleep(2)
                        except:
                            pass
                        continue
                
                # 4개 처리 완료 후 목록 스크롤 (마지막 배치가 아닌 경우)
                if batch_end < max_posts and batch_end < len(results):
                    logger.info(f"📱 '{keyword}' 배치 {batch_start//4 + 1} 완료, 목록 스크롤 중...")
                    self.scroll_list_down()
                    time.sleep(3)  # 목록 로딩 대기
            
            logger.info(f"✅ '{keyword}' 검색 결과 {clicked_count}개 처리 완료")
            return True
            
        except Exception as e:
            logger.error(f"❌ '{keyword}' 검색 결과 처리 실패: {e}")
            return False
    
    def detect_content_type(self):
        """컨텐츠 타입 감지"""
        if self.mock_mode:
            return "image"  # 모의 모드에서는 이미지로 가정
            
        try:
            # 비디오 재생 버튼이 있으면 비디오
            video_btn = self.driver.find_elements(AppiumBy.XPATH, "//android.widget.ImageView[contains(@content-desc, '播放')]")
            if video_btn:
                return "video"
            
            # 이미지 인디케이터가 있으면 이미지
            image_indicator = self.driver.find_elements(AppiumBy.XPATH, "//android.widget.TextView[contains(@text, '/')]")
            if image_indicator:
                return "image"
            
            return "unknown"
            
        except Exception as e:
            logger.error(f"❌ 컨텐츠 타입 감지 실패: {e}")
            return "unknown"
    
    def process_image_content(self, keyword, post_index):
        """이미지 컨텐츠 처리 - 우측 스와이프 → 아래 스크롤"""
        if self.mock_mode:
            logger.info(f"🖼️ 모의 모드: '{keyword}' 이미지 컨텐츠 {post_index} 처리")
            return True
            
        try:
            logger.info(f"️ '{keyword}' 이미지 컨텐츠 {post_index} 처리 시작")
            
            # 1단계: 우측 스와이프 캡처 (10개 제한)
            logger.info(f"📸 1단계: 우측 스와이프 캡처 시작")
            swipe_count = 0
            max_swipes = 10
            
            for i in range(max_swipes):
                if i == 0:
                    # 첫 번째는 초기 스크린샷
                    self.take_screenshot(f"{keyword}_post{post_index}_swipe_{i+1}")
                    logger.info(f"📸 초기 스크린샷 {i+1} 완료")
                    swipe_count += 1
                else:
                    # 우측으로 스와이프
                    self.swipe_right()
                    time.sleep(2)
                    
                    # 스와이프 후 화면 변화 감지
                    if self.is_new_image_loaded():
                        # 신규 이미지가 로드되었으면 스크린샷 촬영
                        self.take_screenshot(f"{keyword}_post{post_index}_swipe_{i+1}")
                        logger.info(f"📸 우측 스와이프 {i+1} 완료 (신규 이미지 감지)")
                        swipe_count += 1
                    else:
                        # 신규 이미지가 없으면 스와이프 중단
                        logger.info(f"📸 우측 스와이프 중단: 신규 이미지 없음 ({i}번째 시도)")
                        break
            
            # 2단계: 아래 스크롤 캡처 (제한 없음)
            logger.info(f"📸 2단계: 아래 스크롤 캡처 시작")
            scroll_count = 0
            while True:
                if not self.can_scroll_more():
                    logger.info(f"📸 더 이상 스크롤할 수 없음: {scroll_count}번째 시도")
                    break
                
                # 아래로 스크롤 (더 많이)
                self.scroll_down_more()
                time.sleep(2)  # SCREENSHOT_DELAY 대신 직접 값 사용
                
                # 스크린샷 촬영
                self.take_screenshot(f"{keyword}_post{post_index}_scroll_{scroll_count+1}")
                
                scroll_count += 1
                logger.info(f"📸 아래 스크롤 {scroll_count} 완료")
            
            logger.info(f"✅ '{keyword}' 이미지 컨텐츠 {post_index} 처리 완료 (우측 {swipe_count}개, 아래 {scroll_count}개)")
            return True
            
        except Exception as e:
            logger.error(f"❌ '{keyword}' 이미지 컨텐츠 {post_index} 처리 실패: {e}")
            return False
    
    def swipe_right(self):
        """우측으로 스와이프"""
        try:
            screen_size = self.driver.get_window_size()
            width = screen_size['width']
            height = screen_size['height']
            
            # 화면 중앙에서 우측으로 스와이프
            start_x = int(width * 0.8)
            start_y = int(height * 0.5)
            end_x = int(width * 0.2)
            end_y = int(height * 0.5)
            
            self.driver.swipe(start_x, start_y, end_x, end_y, 500)
            logger.info("📸 우측 스와이프 완료")
        except Exception as e:
            logger.error(f"❌ 우측 스와이프 실패: {e}")
    
    def scroll_down_more(self):
        """아래로 더 많이 스크롤 (댓글 중복 방지)"""
        try:
            screen_size = self.driver.get_window_size()
            width = screen_size['width']
            height = screen_size['height']
            
            # 화면 중앙에서 아래로 더 많이 스크롤
            start_x = int(width * 0.5)
            start_y = int(height * 0.8)  # 더 아래에서 시작
            end_x = int(width * 0.5)
            end_y = int(height * 0.2)   # 더 위로 끝
            
            self.driver.swipe(start_x, start_y, end_x, end_y, 1000)  # 더 빠르게
            logger.info("📸 아래 스크롤 (더 많이) 완료")
        except Exception as e:
            logger.error(f"❌ 아래 스크롤 실패: {e}")
    
    def scroll_list_down(self):
        """목록에서 아래로 스크롤 (다음 4개 컨텐츠 로드)"""
        try:
            screen_size = self.driver.get_window_size()
            width = screen_size['width']
            height = screen_size['height']
            
            # 목록 영역에서 아래로 스크롤 (간격 두 배로 증가)
            start_x = int(width * 0.5)
            start_y = int(height * 0.8)  # 더 아래에서 시작 (0.7 → 0.8)
            end_x = int(width * 0.5)
            end_y = int(height * 0.2)   # 더 위로 끝 (0.3 → 0.2)
            
            self.driver.swipe(start_x, start_y, end_x, end_y, 1200)  # 더 빠르게 (800 → 1200)
            logger.info("📱 목록 스크롤 완료 (간격 두 배)")
        except Exception as e:
            logger.error(f"❌ 목록 스크롤 실패: {e}")
    
    def is_new_image_loaded(self):
        """스와이프 후 신규 이미지가 로드되었는지 확인"""
        try:
            # 이미지 요소들이 있는지 확인
            image_elements = self.driver.find_elements(AppiumBy.XPATH, "//android.widget.ImageView")
            
            if image_elements:
                # 이미지 요소가 있으면 신규 이미지로 간주
                logger.info(f"🔍 신규 이미지 감지: {len(image_elements)}개 이미지 요소")
                return True
            else:
                # 이미지 요소가 없으면 신규 이미지 없음
                logger.info("🔍 신규 이미지 없음: 이미지 요소 없음")
                return False
                
        except Exception as e:
            logger.error(f"❌ 신규 이미지 감지 실패: {e}")
            return False  # 오류 시 신규 이미지 없음으로 간주
    
    def can_scroll_more(self):
        """더 스크롤할 수 있는지 확인"""
        try:
            # 현재 화면의 스크롤 가능한 요소 확인
            scrollable_elements = self.driver.find_elements(AppiumBy.XPATH, "//*[@scrollable='true']")
            if scrollable_elements:
                # 스크롤 가능한 요소가 있으면 더 스크롤할 수 있음
                return True
            
            # 스크롤 가능한 요소가 없으면 더 이상 스크롤 불가
            return False
            
        except Exception as e:
            logger.error(f"❌ 스크롤 가능 여부 확인 실패: {e}")
            return False
    
    def process_video_content(self, keyword, post_index):
        """비디오 컨텐츠 처리"""
        if self.mock_mode:
            logger.info(f" 모의 모드: '{keyword}' 비디오 컨텐츠 {post_index} 처리")
            return True
            
        try:
            logger.info(f" '{keyword}' 비디오 컨텐츠 {post_index} 처리 시작")
            
            # 비디오 재생 버튼 클릭
            play_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((AppiumBy.XPATH, "//android.widget.ImageView[contains(@content-desc, '播放')]"))
            )
            play_btn.click()
            time.sleep(2)
            
            # 10초간 비디오 캡쳐
            for i in range(10):
                print(f" 비디오 {i+1}/10 캡쳐")
                self.take_screenshot(f"{keyword}_post{post_index}_video_{i+1}")
                time.sleep(1)
            
            # 비디오 일시정지
            self.driver.press_keycode(4)  # 뒤로가기 키
            time.sleep(1)
            
            logger.info(f"✅ '{keyword}' 비디오 컨텐츠 {post_index} 처리 완료")
            return True
            
        except Exception as e:
            logger.error(f"❌ '{keyword}' 비디오 컨텐츠 {post_index} 처리 실패: {e}")
            return False
    
    def take_screenshot(self, filename):
        """스크린샷 촬영"""
        if self.mock_mode:
            logger.info(f"📸 모의 모드: {filename} 스크린샷 촬영")
            return True
            
        try:
            # 저장 경로 설정
            save_path = r"C:\Users\user\Pictures\rednote"
            os.makedirs(save_path, exist_ok=True)
            
            # 파일명 생성
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            full_filename = f"{filename}_{timestamp}.png"
            file_path = os.path.join(save_path, full_filename)
            
            # 스크린샷 촬영
            self.driver.save_screenshot(file_path)
            logger.info(f"📸 스크린샷 저장: {file_path}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ 스크린샷 촬영 실패: {e}")
            return False
    
    def run(self, max_posts_per_keyword=5):
        """크롤러 실행"""
        try:
            logger.info("🚀 RedKeywordCrawler 실행 시작")
            
            # 드라이버 설정
            if not self.setup_driver():
                logger.error("❌ 드라이버 설정 실패")
                return False
            
            # 키워드별 크롤링
            for keyword in self.keywords:
                logger.info(f" 키워드 '{keyword}' 크롤링 시작")
                
                # 검색
                if not self.search_keyword(keyword):
                    logger.error(f"❌ '{keyword}' 검색 실패")
                    continue
                
                # 검색 결과 컨텐츠 클릭
                if not self.click_search_results(keyword, max_posts_per_keyword):
                    logger.error(f"❌ '{keyword}' 검색 결과 클릭 실패")
                    continue
                
                logger.info(f"✅ 키워드 '{keyword}' 크롤링 완료")
                time.sleep(2)  # 키워드 간 대기
            
            logger.info("🎉 모든 키워드 크롤링 완료")
            return True
            
        except Exception as e:
            logger.error(f"❌ 크롤러 실행 실패: {e}")
            return False
        finally:
            self.disconnect()
    
    def disconnect(self):
        """드라이버 연결 해제"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("✅ 드라이버 연결 해제 완료")
            except Exception as e:
                logger.error(f"❌ 드라이버 연결 해제 실패: {e}")

def main():
    """메인 함수"""
    print("🚀 RedKeywordCrawler 시작")
    print("=" * 50)
    
    # 실행 옵션 선택
    print("실행 옵션을 선택하세요:")
    print("1. 모든 키워드 크롤링 (기본값: 5개씩)")
    print("2. 특정 키워드만 크롤링")
    print("3. 모의 모드 (테스트)")
    print("4. 커스텀 설정")
    
    choice = input("선택 (1-4): ").strip()
    
    if choice == "1":
        # 모든 키워드 크롤링
        crawler = RedKeywordCrawler(mock_mode=False)
        crawler.run(max_posts_per_keyword=5)
        
    elif choice == "2":
        # 특정 키워드만 크롤링
        crawler = RedKeywordCrawler(mock_mode=False)
        print("사용 가능한 키워드:")
        for i, keyword in enumerate(crawler.keywords, 1):
            print(f"{i}. {keyword}")
        
        try:
            keyword_index = int(input("키워드 번호 선택: ")) - 1
            if 0 <= keyword_index < len(crawler.keywords):
                selected_keyword = crawler.keywords[keyword_index]
                print(f"선택된 키워드: {selected_keyword}")
                
                # 드라이버 설정
                if crawler.setup_driver():
                    # 검색
                    if crawler.search_keyword(selected_keyword):
                        # 검색 결과 컨텐츠 클릭
                        crawler.click_search_results(selected_keyword, 10)
                crawler.disconnect()
            else:
                print("❌ 잘못된 키워드 번호입니다.")
        except ValueError:
            print("❌ 숫자를 입력해주세요.")
            
    elif choice == "3":
        # 모의 모드
        crawler = RedKeywordCrawler(mock_mode=True)
        crawler.run(max_posts_per_keyword=3)
        
    elif choice == "4":
        # 커스텀 설정
        try:
            max_posts = int(input("키워드당 최대 포스트 수 (기본값: 5): ") or "5")
            crawler = RedKeywordCrawler(mock_mode=False)
            crawler.run(max_posts_per_keyword=max_posts)
        except ValueError:
            print("❌ 숫자를 입력해주세요.")
            
    else:
        print("❌ 잘못된 선택입니다.")

if __name__ == "__main__":
    main()

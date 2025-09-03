#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
샤오홍슈 통합 크롤러
Appium을 사용한 모바일 크롤링과 웹 크롤링을 모두 지원하는 통합 도구
"""

import time
import json
import csv
import os
import re
import requests
import logging
from datetime import datetime
from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from appium.options.android import UiAutomator2Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# 로깅 설정
os.makedirs('log', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename='log/xiaohongshu_crawler.log'
)

class XiaohongshuCrawler:
    def __init__(self, mock_mode=False):
        """
        샤오홍슈 크롤러 초기화
        
        Args:
            mock_mode (bool): 모의 모드로 실행할지 여부
        """
        self.driver = None
        self.mock_mode = mock_mode
        self.screenshots = []
        self.current_key = None
        self.screenshot_counter = 0
        
        # 설정 가져오기
        try:
            from config import *
            self.config = {
                'device_name': DEVICE_NAME,
                'appium_host': APPIUM_HOST,
                'appium_port': APPIUM_PORT,
                'request_delay': REQUEST_DELAY,
                'swipe_delay': SWIPE_DELAY,
                'max_comments': MAX_COMMENTS,
                'max_images': MAX_IMAGES,
                'extract_comments': EXTRACT_COMMENTS,
                'extract_images': EXTRACT_IMAGES
            }
        except ImportError:
            # 기본 설정값
            self.config = {
                'device_name': "Android Device",
                'appium_host': "localhost",
                'appium_port': 4723,
                'request_delay': 2,
                'swipe_delay': 0.5,
                'max_comments': 100,
                'max_images': 20,
                'extract_comments': True,
                'extract_images': True
            }
    
    def setup_driver(self):
        """Appium 드라이버 설정"""
        if self.mock_mode:
            print("🧪 모의 모드로 실행 중...")
            return True
            
        try:
            # UiAutomator2Options 설정
            options = UiAutomator2Options()
            options.platform_name = 'Android'
            options.device_name = self.config['device_name']
            options.automation_name = 'UiAutomator2'
            options.app_package = 'com.xingin.xhs'
            options.app_activity = 'com.xingin.xhs.index.v2.IndexActivityV2'
            options.no_reset = True
            
            # Appium 서버에 연결
            self.driver = webdriver.Remote(
                f'http://{self.config["appium_host"]}:{self.config["appium_port"]}',
                options=options
            )
            
            print("✅ Appium 연결 성공")
            return True
            
        except Exception as e:
            print(f"❌ Appium 연결 실패: {e}")
            print("\n💡 해결 방법:")
            print("1. Android 디바이스/에뮬레이터가 연결되어 있는지 확인")
            print("2. 'adb devices' 명령어로 디바이스 확인")
            print("3. Appium 서버가 실행 중인지 확인")
            return False
    
    def wait_for_login(self):
        """사용자의 로그인 완료를 대기"""
        if self.mock_mode:
            print("🧪 모의 모드: 로그인 단계 건너뜀")
            return
            
        print("📱 샤오홍슈 앱에서 로그인을 완료해주세요...")
        input("로그인 완료 후 Enter를 눌러주세요: ")
    
    def extract_note_id(self, url):
        """URL에서 노트 ID 추출"""
        try:
            # 단축 링크 처리
            if 'xhslink.com' in url:
                print("🔗 단축 링크 감지 - 실제 URL로 변환 중...")
                resolved_url = self.resolve_short_url(url)
                if resolved_url:
                    url = resolved_url
                    print(f"🔄 단축 링크를 실제 URL로 변환: {url}")
                else:
                    print("❌ 단축 링크 해석 실패")
                    return None
            
            # 다양한 URL 패턴에서 노트 ID 추출
            patterns = [
                (r'/explore/([a-zA-Z0-9]{10,})', 'explore/'),
                (r'/discovery/item/([a-zA-Z0-9]{10,})', 'discovery/item/'),
                (r'/([a-zA-Z0-9]{24})', None),
                (r'note_id=([a-zA-Z0-9]{10,})', None)
            ]
            
            for regex, must_contain in patterns:
                if must_contain and must_contain not in url:
                    continue
                match = re.search(regex, url)
                if match:
                    note_id = match.group(1)
                    print(f"✅ 노트 ID 추출: {note_id}")
                    return note_id
            
            print(f"❌ URL에서 노트 ID를 추출할 수 없습니다: {url}")
            return None
            
        except Exception as e:
            print(f"❌ 노트 ID 추출 실패: {e}")
            return None
    
    def resolve_short_url(self, short_url):
        """단축 링크를 실제 URL로 변환"""
        try:
            print(f"🔗 단축 링크 해석 중: {short_url}")
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(short_url, headers=headers, allow_redirects=False, timeout=10)
            
            if response.status_code in [301, 302, 307, 308]:
                resolved_url = response.headers.get('Location')
                if resolved_url:
                    print(f"✅ 단축 링크 해석 완료: {resolved_url}")
                    return resolved_url
            
            print("⚠️ 리다이렉트를 찾을 수 없어 원본 URL 사용")
            return short_url
                
        except Exception as e:
            print(f"❌ 단축 링크 해석 중 오류: {e}")
            return None
    
    def open_note(self, note_id):
        """노트 상세 페이지 열기"""
        if self.mock_mode:
            print(f"🧪 모의 모드: 노트 {note_id} 열기")
            return True
            
        try:
            print(f"🔍 노트 열기 시도: {note_id}")
            
            # URL로 직접 열기
            note_url = f"https://www.xiaohongshu.com/explore/{note_id}"
            print(f"🌐 URL로 열기: {note_url}")
            self.driver.get(note_url)
            time.sleep(5)
            
            # "앱에서 열기" 버튼 클릭
            if self.click_open_in_app_button():
                print("✅ 앱에서 열기 버튼 클릭으로 노트 상세 페이지로 이동")
                time.sleep(3)
                return True
            else:
                print("ℹ️ 앱에서 열기 버튼이 없거나 클릭 실패, 현재 페이지에서 계속 진행")
                return True
                
        except Exception as e:
            print(f"❌ 노트 열기 실패: {e}")
            return False
    
    def click_open_in_app_button(self):
        """'앱에서 열기' 버튼을 찾아 클릭"""
        try:
            button_selectors = [
                "//*[contains(@text, '앱에서 열기')]",
                "//*[contains(@text, '앱으로 열기')]",
                "//*[contains(@text, 'Open in App')]",
                "//*[contains(@text, 'View in App')]",
                "//*[@content-desc='앱에서 열기']",
                "//*[@content-desc='Open in App']"
            ]
            
            for selector in button_selectors:
                try:
                    button = self.driver.find_element(AppiumBy.XPATH, selector)
                    if button.is_displayed() and button.is_enabled():
                        print(f"✅ '앱에서 열기' 버튼 발견: {selector}")
                        button.click()
                        time.sleep(2)
                        return True
                except:
                    continue
            
            print("❌ '앱에서 열기' 버튼을 찾을 수 없습니다")
            return False
            
        except Exception as e:
            print(f"❌ 앱에서 열기 버튼 클릭 실패: {e}")
            return False
    
    def detect_content_type(self):
        """현재 페이지의 컨텐츠 타입을 감지"""
        try:
            print("🔍 컨텐츠 타입 감지 중...")
            
            # 동영상 관련 요소들 찾기
            video_indicators = [
                "//*[contains(@text, '재생')]",
                "//*[contains(@text, 'Play')]",
                "//*[contains(@text, '동영상')]",
                "//*[contains(@text, 'Video')]",
                "//*[contains(@text, '00:')]",
                "//*[contains(@text, '01:')]",
                "//*[contains(@text, '02:')]"
            ]
            
            for indicator in video_indicators:
                try:
                    elements = self.driver.find_elements(AppiumBy.XPATH, indicator)
                    if elements:
                        print(f"🎥 동영상 컨텐츠 감지됨")
                        return "video"
                except:
                    continue
            
            # 시간 패턴 확인
            try:
                all_text_elements = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.TextView")
                for elem in all_text_elements:
                    text = elem.text.strip()
                    if text:
                        time_pattern = r'^\d{1,2}:\d{2}$'
                        if re.match(time_pattern, text):
                            print(f"🎥 동영상 컨텐츠 감지됨 (시간 패턴: {text})")
                            return "video"
            except:
                pass
            
            print("📷 사진 컨텐츠로 처리")
            return "image"
            
        except Exception as e:
            print(f"❌ 컨텐츠 타입 감지 실패: {e}")
            return "image"
    
    def take_screenshot(self, description=""):
        """스크린샷 촬영"""
        try:
            screenshots_dir = r"C:\Users\user\Pictures\rednote"
            os.makedirs(screenshots_dir, exist_ok=True)
            
            self.screenshot_counter += 1
            if self.current_key:
                filename = f"{self.current_key}_{self.screenshot_counter}.png"
            else:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}_{description}.png"
            
            filepath = os.path.join(screenshots_dir, filename)
            self.driver.save_screenshot(filepath)
            
            print(f"📸 스크린샷 촬영: {filename}")
            self.screenshots.append({
                'timestamp': datetime.now().strftime("%Y%m%d_%H%M%S'),
                'key': self.current_key,
                'index': self.screenshot_counter,
                'description': description,
                'filepath': filepath
            })
            return filepath
            
        except Exception as e:
            print(f"❌ 스크린샷 촬영 실패: {e}")
            return None
    
    def process_image_content(self):
        """이미지 컨텐츠 처리"""
        try:
            print("🖼️ 이미지 컨텐츠 처리 시작")
            
            # 20장 캡쳐 (19번 스와이프)
            for i in range(20):
                print(f"📸 이미지 {i+1}/20 캡쳐")
                self.take_screenshot(f"image_swipe_{i+1}")
                
                if i < 19:  # 마지막은 스와이프 불필요
                    try:
                        screen_size = self.driver.get_window_size()
                        width = screen_size['width']
                        height = screen_size['height']
                        start_x = int(width * 0.8)
                        end_x = int(width * 0.2)
                        y = int(height * 0.4)
                        
                        print(f"👉 이미지 우측 스와이프: ({start_x},{y}) -> ({end_x},{y})")
                        self.driver.swipe(start_x, y, end_x, y, 500)
                        time.sleep(1)
                    except Exception as e:
                        print(f"⚠️ 이미지 스와이프 오류: {e}")
                        break
            
            # 5회 스크롤 캡쳐
            for i in range(5):
                print(f"📜 이미지 스크롤 {i+1}/5...")
                self.perform_swipe(start_ratio=5/6, end_ratio=0.2, duration=1000)
                self.take_screenshot(f"image_scroll_{i+1}")
                time.sleep(1)
            
            print("✅ 이미지 컨텐츠 처리 완료")
            
        except Exception as e:
            print(f"❌ 이미지 컨텐츠 처리 실패: {e}")
    
    def process_video_content(self):
        """동영상 컨텐츠 처리"""
        try:
            print("🎥 동영상 컨텐츠 처리 시작")
            
            # 초기 캡쳐
            self.take_screenshot("video_initial")
            time.sleep(1)
            self.take_screenshot("video_after_1sec")
            time.sleep(1)
            self.take_screenshot("video_after_2sec")
            
            # 펼쳐보기 버튼 클릭
            if self.click_expand_button():
                print("✅ 펼쳐보기 버튼 클릭 성공")
                time.sleep(1)
                self.take_screenshot("video_after_expand")
                
                # X 버튼 클릭
                if self.click_close_button():
                    print("✅ X 버튼 클릭 성공")
                    time.sleep(2)
                else:
                    print("⚠️ X 버튼 클릭 실패 - 뒤로가기 키 사용")
                    self.driver.press_keycode(4)
                    time.sleep(2)
            else:
                print("ℹ️ 펼쳐보기 버튼이 없어서 건너뜀")
            
            # 댓글 영역 스크롤 캡쳐
            if self.click_comment_button():
                print("✅ 댓글 버튼 클릭 성공")
                
                for i in range(5):
                    print(f"📜 동영상 댓글 스크롤 {i+1}/5...")
                    self.perform_swipe(start_ratio=5/6, end_ratio=0.5, duration=1000)
                    self.take_screenshot(f"video_comment_scroll_{i+1}")
                    time.sleep(1)
            else:
                print("⚠️ 댓글 버튼 클릭 실패")
            
            print("✅ 동영상 컨텐츠 처리 완료")
                
        except Exception as e:
            print(f"❌ 동영상 컨텐츠 처리 실패: {e}")
    
    def click_expand_button(self):
        """펼쳐보기 버튼 클릭"""
        try:
            expand_selectors = [
                "//*[contains(@text, '펼쳐 보기')]",
                "//*[contains(@text, '펼쳐보기')]",
                "//*[contains(@text, '더보기')]",
                "//*[contains(@text, 'Expand')]",
                "//*[contains(@text, 'More')]"
            ]
            
            for selector in expand_selectors:
                try:
                    elements = self.driver.find_elements(AppiumBy.XPATH, selector)
                    for elem in elements:
                        if elem.is_displayed() and elem.is_enabled():
                            print(f"📖 펼쳐보기 버튼 발견: {selector}")
                            elem.click()
                            time.sleep(2)
                            return True
                except:
                    continue
            
            print("⚠️ 펼쳐보기 버튼을 찾을 수 없습니다")
            return False
                
        except Exception as e:
            print(f"❌ 펼쳐보기 버튼 클릭 실패: {e}")
            return False
    
    def click_close_button(self):
        """우측 상단 X 버튼 클릭"""
        try:
            close_selectors = [
                "//*[contains(@text, 'X')]",
                "//*[contains(@text, '×')]",
                "//*[contains(@text, '닫기')]",
                "//*[contains(@text, 'Close')]",
                "//*[@content-desc='닫기']",
                "//*[@content-desc='Close']"
            ]
            
            for selector in close_selectors:
                try:
                    elements = self.driver.find_elements(AppiumBy.XPATH, selector)
                    for elem in elements:
                        if elem.is_displayed() and elem.is_enabled():
                            print(f"❌ X 버튼 발견: {elem.text or elem.get_attribute('content-desc')}")
                            elem.click()
                            time.sleep(1)
                            return True
                except:
                    continue
            
            # 우측 상단 영역 클릭 시도
            try:
                screen_size = self.driver.get_window_size()
                width = screen_size['width']
                height = screen_size['height']
                
                close_x = int(width * 0.9)
                close_y = int(height * 0.1)
                
                print(f"👉 우측 상단 영역 클릭 시도: ({close_x}, {close_y})")
                self.driver.execute_script("mobile: clickGesture", {"x": close_x, "y": close_y})
                time.sleep(1)
                return True
            except Exception as e:
                print(f"❌ 우측 상단 영역 클릭 실패: {e}")
                return False
            
        except Exception as e:
            print(f"❌ X 버튼 클릭 실패: {e}")
            return False
    
    def click_comment_button(self):
        """댓글 버튼 클릭"""
        try:
            print("🔍 댓글 버튼 검색...")
            
            # 숫자 리스트에서 두 번째 숫자(댓글 수) 찾기
            text_elements = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.TextView")
            number_elems = []
            
            for elem in text_elements:
                try:
                    text = elem.text.strip()
                    if re.match(r'^[0-9]+(\.[0-9]+)?[만천KMB]?$|^[0-9]+$', text):
                        number_elems.append(elem)
                except Exception:
                    continue
            
            if len(number_elems) < 2:
                print("❌ 숫자 리스트에서 두 번째 숫자를 찾을 수 없습니다")
                return False
            
            comment_elem = number_elems[1]
            comment_loc = comment_elem.location
            comment_size = comment_elem.size
            
            # 댓글 숫자 바로 위를 클릭
            tap_x = comment_loc['x'] + comment_size['width'] // 2
            tap_y = comment_loc['y'] - 40
            
            print(f"👉 댓글 버튼 직접 터치: ({tap_x}, {tap_y})")
            self.driver.execute_script("mobile: clickGesture", {"x": tap_x, "y": tap_y})
            time.sleep(2)
            return True
            
        except Exception as e:
            print(f"❌ 댓글 버튼 클릭 실패: {e}")
            return False
    
    def perform_swipe(self, start_ratio=0.8, end_ratio=0.2, duration=1000):
        """스크롤 수행"""
        try:
            screen_size = self.driver.get_window_size()
            width = screen_size['width']
            height = screen_size['height']
            
            start_x = width // 2
            start_y = int(height * start_ratio)
            end_x = width // 2
            end_y = int(height * end_ratio)
            
            print(f"📱 스크롤: ({start_x}, {start_y}) → ({end_x}, {end_y})")
            self.driver.swipe(start_x, start_y, end_x, end_y, duration)
            time.sleep(1)
            
        except Exception as e:
            print(f"❌ 스크롤 실패: {e}")
    
    def process_content(self, url, key=None):
        """컨텐츠 처리 (메인 로직)"""
        try:
            print(f"\n🔗 컨텐츠 처리 시작: {url}")
            print(f"🔑 키: {key}")
            
            # 현재 key 설정 및 스크린샷 카운터 초기화
            self.current_key = key
            self.screenshot_counter = 0
            
            # 노트 ID 추출
            note_id = self.extract_note_id(url)
            if not note_id:
                print("❌ 노트 ID 추출 실패")
                return False
            
            # 노트 열기
            if not self.open_note(note_id):
                print("❌ 노트 열기 실패")
                return False
            
            # 컨텐츠 타입 감지
            content_type = self.detect_content_type()
            print(f"📋 감지된 컨텐츠 타입: {content_type}")
            
            # 컨텐츠 타입별 처리
            if content_type == "image":
                self.process_image_content()
            else:
                self.process_video_content()
            
            return True
            
        except Exception as e:
            print(f"❌ 컨텐츠 처리 실패: {e}")
            return False
    
    def save_results(self):
        """결과 저장"""
        if not self.screenshots:
            print("⚠️ 저장할 스크린샷이 없습니다")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # JSON 저장
        json_file = f"rednote_results_{timestamp}.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(self.screenshots, f, ensure_ascii=False, indent=2)
        
        # CSV 저장
        csv_file = f"rednote_results_{timestamp}.csv"
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['timestamp', 'key', 'index', 'description', 'filepath'])
            writer.writeheader()
            for screenshot in self.screenshots:
                writer.writerow(screenshot)
        
        print(f"💾 결과 저장 완료: {json_file}, {csv_file}")
        print(f"📸 총 {len(self.screenshots)}개의 스크린샷이 촬영되었습니다")
    
    def run(self, urls_with_keys):
        """메인 실행 함수"""
        print("🚀 샤오홍슈 크롤러 시작")
        
        # Appium 설정
        if not self.setup_driver():
            return
        
        # 로그인 대기
        self.wait_for_login()
        
        # URL 처리
        print(f"\n📋 {len(urls_with_keys)}개 URL 처리 시작")
        
        for i, (key, url) in enumerate(urls_with_keys, 1):
            print(f"\n--- {i}/{len(urls_with_keys)} ---")
            print(f"🔑 키: {key}")
            print(f"🔗 URL: {url}")
            
            success = self.process_content(url, key)
            
            if success:
                print(f"✅ URL {i} 처리 완료")
            else:
                print(f"❌ URL {i} 처리 실패")
            
            # 요청 간 대기
            if i < len(urls_with_keys):
                time.sleep(self.config['request_delay'])
        
        # 결과 저장
        self.save_results()
        
        print(f"\n✅ 모든 처리 완료!")
    
    def disconnect(self):
        """리소스 정리"""
        if self.driver:
            self.driver.quit()
            print("🔌 디바이스 연결 해제")

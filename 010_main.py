#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
샤오홍슈 크롤러 메인 실행 스크립트
"""

import sys
import os
from xiaohongshu_crawler import XiaohongshuCrawler

def main():
    """메인 실행 함수"""
    print("🚀 샤오홍슈 크롤러 실행")
    
    # 모의 모드 확인
    mock_mode = '--mock' in sys.argv
    
    try:
        # 설정 파일에서 URL 가져오기
        from config import XIAOHONGSHU_URLS, MAX_URLS
        
        if not XIAOHONGSHU_URLS:
            print("❌ 크롤링할 URL이 없습니다.")
            print("💡 config.py에서 URL을 확인하거나 수동으로 입력해주세요.")
            return
        
        # URL 개수 제한 적용
        urls_to_process = list(XIAOHONGSHU_URLS.items())[:MAX_URLS]
        print(f"📊 처리할 URL 수: {len(urls_to_process)}개 (전체 {len(XIAOHONGSHU_URLS)}개 중)")
        
        # 크롤러 실행
        crawler = XiaohongshuCrawler(mock_mode=mock_mode)
        
        try:
            crawler.run(urls_to_process)
        except KeyboardInterrupt:
            print("\n⚠️ 사용자에 의해 중단되었습니다.")
        except Exception as e:
            print(f"❌ 크롤러 실행 중 오류: {e}")
        finally:
            crawler.disconnect()
            
    except ImportError:
        print("❌ config.py 파일을 찾을 수 없습니다.")
        print("💡 config.py 파일이 같은 디렉토리에 있는지 확인해주세요.")
        return
    except Exception as e:
        print(f"❌ 설정 파일 로드 중 오류: {e}")
        return

def run_with_custom_urls():
    """사용자 정의 URL로 실행"""
    print("🔗 사용자 정의 URL로 크롤링 실행")
    
    urls = {}
    print("\n📝 크롤링할 URL을 입력해주세요:")
    print("(형식: key,url - 예: RED_2024-01-15_KOL_NAME,https://...)")
    print("(빈 줄 입력 시 종료)")
    
    while True:
        try:
            line = input("URL 입력: ").strip()
            if not line:
                break
            
            if ',' in line:
                key, url = line.split(',', 1)
                urls[key.strip()] = url.strip()
                print(f"✅ 추가됨: {key.strip()}")
            else:
                print("❌ 형식이 잘못되었습니다. 'key,url' 형태로 입력해주세요.")
                
        except KeyboardInterrupt:
            print("\n⚠️ 입력이 중단되었습니다.")
            break
        except Exception as e:
            print(f"❌ 입력 처리 중 오류: {e}")
    
    if not urls:
        print("❌ URL이 입력되지 않았습니다.")
        return
    
    print(f"\n📊 입력된 URL: {len(urls)}개")
    
    # 크롤러 실행
    crawler = XiaohongshuCrawler()
    
    try:
        crawler.run(list(urls.items()))
    except KeyboardInterrupt:
        print("\n⚠️ 사용자에 의해 중단되었습니다.")
    except Exception as e:
        print(f"❌ 크롤러 실행 중 오류: {e}")
    finally:
        crawler.disconnect()

if __name__ == "__main__":
    print("=== 샤오홍슈 크롤러 ===")
    print("1. 설정 파일의 URL로 실행")
    print("2. 사용자 정의 URL로 실행")
    print("3. 모의 모드로 실행 (--mock)")
    
    choice = input("\n실행 방법을 선택하세요 (1/2): ").strip()
    
    if choice == "2":
        run_with_custom_urls()
    else:
        main()

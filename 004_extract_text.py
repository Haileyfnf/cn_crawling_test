#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GPT-4o 기반 이미지 텍스트 추출 처리기
OpenAI GPT-4o를 사용하여 이미지에서 텍스트를 추출하는 도구
"""

import os
import json
import csv
import base64
from datetime import datetime
import requests
import logging
from typing import Optional, List, Dict, Any

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GPT4oProcessor:
    def __init__(self, api_key: str = None, model: str = "gpt-4o", max_tokens: int = 1000):
        """
        GPT-4o 처리기 초기화
        
        Args:
            api_key (str): OpenAI API 키 (None이면 config.py에서 가져옴)
            model (str): 사용할 GPT 모델 (기본값: gpt-4o)
            max_tokens (int): 최대 토큰 수 (기본값: 1000)
        """
        # API 키 설정 (config.py 우선, 없으면 직접 입력)
        if not api_key:
            try:
                from config import OPENAI_API_KEY
                api_key = OPENAI_API_KEY
                logger.info("✅ config.py에서 API 키를 가져왔습니다")
            except ImportError:
                logger.warning("⚠️ config.py에서 API 키를 찾을 수 없습니다")
                api_key = None
        
        if not api_key:
            logger.error("❌ OpenAI API 키가 필요합니다")
            raise ValueError("OpenAI API 키가 필요합니다")
        
        self.api_key = api_key
        self.model = model
        self.max_tokens = max_tokens
        self.api_url = "https://api.openai.com/v1/chat/completions"
        
        logger.info(f"✅ GPT-4o 처리기 초기화 완료 (모델: {model})")
    
    def encode_image_to_base64(self, image_path: str) -> Optional[str]:
        """이미지를 base64로 인코딩"""
        try:
            with open(image_path, "rb") as image_file:
                return base64.b64encode(image_file.read()).decode('utf-8')
        except Exception as e:
            logger.error(f"❌ 이미지 인코딩 실패: {e}")
            return None
    
    def extract_text_from_image(self, image_path: str, prompt: str = None) -> Optional[str]:
        """GPT-4o를 사용하여 이미지에서 텍스트 추출"""
        if not os.path.exists(image_path):
            logger.error(f"❌ 이미지 파일을 찾을 수 없습니다: {image_path}")
            return None
        
        # 기본 프롬프트 설정 (텍스트 추출에 특화)
        if not prompt:
            prompt = """이 이미지에서 모든 텍스트를 정확하게 추출해주세요.
            
            요구사항:
            1. 제목, 본문, 댓글 등 모든 텍스트 요소를 포함
            2. 한국어와 중국어가 섞여있으면 원문 그대로 유지
            3. 텍스트의 순서와 구조를 보존
            4. 불필요한 설명이나 해석은 제외하고 순수 텍스트만 추출
            5. 이미지에 텍스트가 없다면 "텍스트 없음"이라고 응답
            
            응답 형식:
            - 텍스트가 있는 경우: 추출된 텍스트만 출력
            - 텍스트가 없는 경우: "텍스트 없음" 출력"""
        
        try:
            # 이미지를 base64로 인코딩
            base64_image = self.encode_image_to_base64(image_path)
            if not base64_image:
                return None
            
            # API 요청 데이터 구성
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }
            
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": prompt
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ],
                "max_tokens": self.max_tokens,
                "temperature": 0.1  # 낮은 temperature로 일관된 결과
            }
            
            # API 요청 전송
            logger.info(f"🔍 GPT-4o로 텍스트 추출 중: {os.path.basename(image_path)}")
            response = requests.post(self.api_url, headers=headers, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                extracted_text = result['choices'][0]['message']['content']
                logger.info(f"✅ GPT-4o 텍스트 추출 완료: {len(extracted_text)}자")
                return extracted_text
            else:
                logger.error(f"❌ GPT-4o API 오류: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"❌ GPT-4o 텍스트 추출 실패: {e}")
            return None
    
    def process_screenshots(self, screenshots_dir: str, output_dir: str = ".", prompt: str = None) -> Optional[List[Dict[str, Any]]]:
        """스크린샷 폴더의 모든 이미지에서 텍스트 추출"""
        if not os.path.exists(screenshots_dir):
            logger.error(f"❌ 스크린샷 폴더를 찾을 수 없습니다: {screenshots_dir}")
            return None
        
        # 이미지 파일 찾기
        image_extensions = ['.png', '.jpg', '.jpeg']
        image_files = []
        
        for file in os.listdir(screenshots_dir):
            if any(file.lower().endswith(ext) for ext in image_extensions):
                image_files.append(os.path.join(screenshots_dir, file))
        
        if not image_files:
            logger.warning("⚠️ 처리할 이미지 파일이 없습니다.")
            return None
        
        logger.info(f"📸 {len(image_files)}개의 이미지 파일에서 텍스트 추출 시작")
        
        # 텍스트 추출 결과 저장
        results = []
        for i, image_path in enumerate(image_files, 1):
            filename = os.path.basename(image_path)
            logger.info(f"📝 처리 중: {i}/{len(image_files)} - {filename}")
            
            text = self.extract_text_from_image(image_path, prompt)
            
            result = {
                'filename': filename,
                'filepath': image_path,
                'extracted_text': text or "",
                'timestamp': datetime.now().strftime("%Y%m%d_%H%M%S"),
                'ocr_method': 'gpt4o',
                'model': self.model,
                'status': 'success' if text else 'failed'
            }
            results.append(result)
            
            # API 요청 간 대기 (rate limit 방지)
            if i < len(image_files):
                logger.info("⏳ API 요청 간 대기 중... (3초)")
                import time
                time.sleep(3)
        
        # 결과 저장
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # JSON 저장
        json_file = os.path.join(output_dir, f"rednote_gpt4o_results_{timestamp}.json")
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        # CSV 저장
        csv_file = os.path.join(output_dir, f"rednote_gpt4o_results_{timestamp}.csv")
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['filename', 'filepath', 'extracted_text', 'timestamp', 'ocr_method', 'model', 'status'])
            writer.writeheader()
            for result in results:
                writer.writerow(result)
        
        logger.info(f"💾 GPT-4o 결과 저장 완료: {json_file}, {csv_file}")
        return results
    
    def process_single_image(self, image_path: str, output_dir: str = ".", prompt: str = None) -> Optional[Dict[str, Any]]:
        """단일 이미지에서 텍스트 추출"""
        if not os.path.exists(image_path):
            logger.error(f"❌ 이미지 파일을 찾을 수 없습니다: {image_path}")
            return None
        
        text = self.extract_text_from_image(image_path, prompt)
        
        result = {
            'filename': os.path.basename(image_path),
            'filepath': image_path,
            'extracted_text': text or "",
            'timestamp': datetime.now().strftime("%Y%m%d_%H%M%S"),
            'ocr_method': 'gpt4o',
            'model': self.model,
            'status': 'success' if text else 'failed'
        }
        
        # 결과 저장
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_file = os.path.join(output_dir, f"rednote_gpt4o_single_{timestamp}.json")
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        logger.info(f"💾 단일 GPT-4o 결과 저장 완료: {json_file}")
        return result
    
    def analyze_content_type(self, image_path: str) -> Optional[str]:
        """이미지의 컨텐츠 타입 분석 (이미지/동영상/텍스트 등)"""
        prompt = """이 이미지가 어떤 종류의 컨텐츠인지 간단히 분석해주세요.
        
        다음 중 하나로 분류하고 간단한 설명을 제공해주세요:
        - 이미지 갤러리 (여러 장의 사진)
        - 동영상 컨텐츠
        - 텍스트 중심 포스트
        - 제품 리뷰
        - 여행/음식/패션 등 라이프스타일
        - 기타
        
        응답 형식: [분류] - [간단한 설명]"""
        
        return self.extract_text_from_image(image_path, prompt)

def main():
    """메인 실행 함수"""
    print("🤖 GPT-4o 이미지 텍스트 추출기 시작")
    
    try:
        # GPT-4o 처리기 초기화 (config.py에서 API 키 자동 로드)
        processor = GPT4oProcessor()
        
        # 스크린샷 폴더에서 텍스트 추출
        screenshots_dir = r"C:\Users\user\Pictures\rednote"
        
        if os.path.exists(screenshots_dir):
            print(f"📁 스크린샷 폴더 발견: {screenshots_dir}")
            
            # 사용자 선택
            choice = input("\n어떤 작업을 수행하시겠습니까?\n1. 전체 폴더 처리\n2. 단일 이미지 처리\n3. 컨텐츠 타입 분석\n선택 (1-3): ").strip()
            
            if choice == "1":
                results = processor.process_screenshots(screenshots_dir)
                if results:
                    print(f"✅ {len(results)}개 이미지에서 텍스트 추출 완료")
                else:
                    print("❌ 텍스트 추출 실패")
                    
            elif choice == "2":
                image_files = [f for f in os.listdir(screenshots_dir) 
                             if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
                if image_files:
                    print("\n📸 처리할 이미지 선택:")
                    for i, filename in enumerate(image_files[:10], 1):  # 최대 10개만 표시
                        print(f"{i}. {filename}")
                    
                    try:
                        selection = int(input(f"번호 선택 (1-{min(len(image_files), 10)}): ")) - 1
                        if 0 <= selection < len(image_files):
                            selected_image = os.path.join(screenshots_dir, image_files[selection])
                            result = processor.process_single_image(selected_image)
                            if result:
                                print(f"✅ 단일 이미지 텍스트 추출 완료: {image_files[selection]}")
                            else:
                                print("❌ 텍스트 추출 실패")
                        else:
                            print("❌ 잘못된 선택입니다.")
                    except ValueError:
                        print("❌ 숫자를 입력해주세요.")
                else:
                    print("❌ 처리할 이미지가 없습니다.")
                    
            elif choice == "3":
                image_files = [f for f in os.listdir(screenshots_dir) 
                             if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
                if image_files:
                    print("\n📸 분석할 이미지 선택:")
                    for i, filename in enumerate(image_files[:5], 1):  # 최대 5개만 표시
                        print(f"{i}. {filename}")
                    
                    try:
                        selection = int(input(f"번호 선택 (1-{min(len(image_files), 5)}): ")) - 1
                        if 0 <= selection < len(image_files):
                            selected_image = os.path.join(screenshots_dir, image_files[selection])
                            content_type = processor.analyze_content_type(selected_image)
                            if content_type:
                                print(f"✅ 컨텐츠 타입 분석 완료: {image_files[selection]}")
                                print(f"📋 분석 결과: {content_type}")
                            else:
                                print("❌ 컨텐츠 타입 분석 실패")
                        else:
                            print("❌ 잘못된 선택입니다.")
                    except ValueError:
                        print("❌ 숫자를 입력해주세요.")
                else:
                    print("❌ 분석할 이미지가 없습니다.")
            else:
                print("❌ 잘못된 선택입니다.")
        else:
            print(f"❌ 스크린샷 폴더를 찾을 수 없습니다: {screenshots_dir}")
            
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        print("💡 해결 방법:")
        print("1. config.py에 OPENAI_API_KEY가 설정되어 있는지 확인")
        print("2. API 키가 유효한지 확인")
        print("3. 인터넷 연결 상태 확인")

if __name__ == "__main__":
    main()

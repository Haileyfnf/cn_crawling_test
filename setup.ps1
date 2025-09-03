Write-Host "========================================" -ForegroundColor Green
Write-Host "샤오홍슈 크롤러 환경 설정" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

Write-Host ""
Write-Host "1. 가상환경 활성화 중..." -ForegroundColor Yellow
& "venv\Scripts\Activate.ps1"

Write-Host ""
Write-Host "2. pip 업그레이드 중..." -ForegroundColor Yellow
python -m pip install --upgrade pip

Write-Host ""
Write-Host "3. 필요한 패키지 설치 중..." -ForegroundColor Yellow
pip install -r requirements.txt

Write-Host ""
Write-Host "4. 설치 완료!" -ForegroundColor Green
Write-Host ""
Write-Host "가상환경을 활성화하려면 다음 명령어를 실행하세요:" -ForegroundColor Cyan
Write-Host "venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host ""
Write-Host "가상환경을 비활성화하려면 다음 명령어를 실행하세요:" -ForegroundColor Cyan
Write-Host "deactivate" -ForegroundColor White
Write-Host ""
Write-Host "계속하려면 아무 키나 누르세요..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

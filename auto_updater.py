# GachaPulse — 6시간마다 자동으로 픽업 일정을 수집해 data.json을 갱신하는 워크플로우
name: Auto Update Gacha Pickups

on:
  schedule:
    # 매일 6시간마다 실행 (UTC 00:00, 06:00, 12:00, 18:00 = KST 09:00, 15:00, 21:00, 03:00)
    - cron: "0 */6 * * *"
  # GitHub Actions 탭에서 'Run workflow' 버튼으로 수동 즉시 실행도 가능
  workflow_dispatch:

permissions:
  # 봇이 업데이트된 data.json과 캐시 이미지를 저장소에 직접 커밋/푸시할 수 있도록 권한 부여
  contents: write

jobs:
  update-pickups:
    runs-on: ubuntu-latest

    steps:
      - name: 1. 저장소 코드 체크아웃
        uses: actions/checkout@v4

      - name: 2. Python 환경 설정
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: 3. 필수 라이브러리 설치
        run: |
          python -m pip install --upgrade pip
          pip install requests

      - name: 4. 픽업 자동 수집 봇 실행
        env:
          # GitHub 저장소 Settings > Secrets and variables > Actions에 GEMINI_API_KEY 등록 필요
          GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
          GEMINI_MODEL: "gemini-2.5-flash"
        run: python auto_updater.py

      - name: 5. 변경된 data.json 및 배너 이미지 자동 커밋 & 푸시
        run: |
          git config --local user.email "github-actions[bot]@users.noreply.github.com"
          git config --local user.name "GachaPulse Auto Bot"
          git add data.json assets/banners || true
          if git diff --staged --quiet; then
            echo "변경된 픽업 데이터가 없습니다."
          else
            git commit -m "chore: auto-update gacha pickup schedule (KST)"
            git push
          fi

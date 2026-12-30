# 멀티봇 실행기 PC판 (Claude · ChatGPT · Gemini)

PC에서 실행하는 프로그램입니다. 일하는 AI와 검증하는 AI를 따로 고를 수 있습니다.

## 시작

1. [Python](https://www.python.org/downloads/) 3.8 이상을 설치합니다. Windows는 설치 화면에서 **Add python.exe to PATH**를 켭니다.
2. Windows는 `start.bat`을 더블클릭합니다. Mac은 터미널에서 `sh start.command`를 실행합니다.
3. 열린 화면의 **AI 연결**에서 쓸 AI의 API 키를 넣고 **저장**을 누릅니다. 하나만 있어도 됩니다.
4. **작업할 AI**와 모델을 고르고 업무를 실행합니다. 영어 화면은 주소 끝에 `en`을 붙입니다.

## API 키 발급

- Claude: https://platform.claude.com
- ChatGPT(OpenAI): https://platform.openai.com/api-keys
- Gemini: https://aistudio.google.com/apikey

API 요금은 챗GPT Plus, Claude Pro 같은 구독료와 별개입니다. 각 사이트에서 월 사용 한도를 먼저 정해 두세요. 웹 검색은 추가 요금이 붙을 수 있습니다.

## 보안

- 키는 이 PC의 홈 폴더 `.multibot/config.json`에 **암호화 없이** 저장됩니다. 공용 PC에서는 쓰지 마세요. 화면의 **키 삭제**로 지울 수 있습니다.
- 환경 변수 `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`도 읽습니다.
- 프로그램은 이 PC에서만 열립니다. 업무와 자료는 고른 AI 회사로 전송됩니다.
- ChatGPT는 계산 도구를 쓰는 요청에서 대화가 OpenAI에 보관될 수 있습니다.
- Gemini 무료 구간에 넣은 내용은 구글의 제품 개선에 쓰일 수 있습니다. 비공개 자료를 넣지 마세요.

## 시험 상태

세 회사의 응답 형식을 흉내 낸 서버로 시험했습니다. 실제 API 키로는 아직 시험하지 않았습니다.

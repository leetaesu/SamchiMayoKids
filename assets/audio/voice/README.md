# 음성 안내 파일

동물마을 배움터의 음성 안내는 기기 기본 TTS 대신 미리 생성한 MP3를 재생해요.

- 음성: `ko-KR-SunHiNeural` (한국어 여성 음성)
- 속도 `+15%`, 음높이 `+15Hz` — 밝고 경쾌하게, 답답하지 않게 조정했어요.
- `clips.json`: 생성할 문구 목록이에요. 전체 문장을 문장마다 만들면
  숫자 조합만 1만 개가 넘어서, 단어·숫자·고정 문구 조각으로 나눠
  재사용하는 방식으로 만들었어요. 같은 문구는 한 번만 생성해요.
- `greet.mp3`, `guide.mp3`, `qa.mp3`, `hangul.mp3`, `math.mp3`,
  `english.mp3`, `story.mp3`, `etc.mp3`: 카테고리별 음성 팩이에요.
  필요한 팩만 내려받아 재생하므로 모바일에서도 가볍게 동작해요.
- `voice-manifest.json`: 문구마다 어느 팩의 몇 초 지점인지 적혀 있어요.
  같은 내용이 `index.html` 안에도 들어 있어요.
- 다시 만들려면: `pip install edge-tts` 후 `python generate_voice.py`
  (ffmpeg 필요). 아이 이름처럼 미리 알 수 없는 문구는 기기 음성으로 읽어요.

## 이용 조건 확인 (2026-12-31 확인)

`edge-tts`는 Microsoft Edge의 온라인 음성 서비스를 쓰는 비공식 도구예요.
Microsoft는 Edge 음성으로 만든 오디오를 공개 배포·상업 이용할 수 있다는
조건을 공개 문서로 명시하지 않았어요. 그래서 이 음성 파일들을 GitHub
Pages나 앱스토어에 공개 배포하기 전에는 아래를 확인해 주세요.

- Edge TTS 상업 이용 관련 Microsoft Q&A:
  https://learn.microsoft.com/en-us/answers/questions/6102333/is-microsoft-edge-tts-permitted-for-commercial-use
- 공개 배포용으로는 같은 음성(ko-KR-SunHiNeural)을 Azure AI Speech
  유료 등급(S0)으로 생성하는 쪽이 조건이 분명해요. 무료 등급(F0)은
  상업 이용 권한이 명시돼 있지 않아요:
  https://learn.microsoft.com/en-us/answers/questions/6085784/commercial-use-of-azure-ai-speech-free-tier-f0-neu

Azure로 다시 만들 때도 `clips.json` 문구 목록과 팩 구조를 그대로 쓸 수 있어요.

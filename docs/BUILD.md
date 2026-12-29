# 빌드 방법

글꼴 파일과 원본 ROM, 에뮬레이터 코어는 저장소에 없으므로 아래처럼 준비합니다. (Windows 기준)

## 준비
폴더 하나(예: `game/`)를 만들고 그 안의 `work/`에 이 저장소를 둡니다.
- Python 3.11 이상, Pillow, NumPy
- `work/data/orig.sfc` — 원본 `Jikkyou Powerful Pro Yakyuu '94 (Japan).sfc`(README의 해시와 일치)
- `work/data/` — `meta/` 폴더의 json 파일을 복사
- `work/fonts/` — `Galmuri7.ttf`, `Galmuri9.ttf`, `Galmuri11.ttf`, `Galmuri11-Bold.ttf`, `Galmuri11-Condensed.ttf`, `Galmuri14.ttf`
- `game/` — 나눔스퀘어 네오 `NanumSquareNeo-aLt·bRg·cBd·dEb·eHv.ttf`, 서울한강체 `SeoulHangangB·EB.ttf`
- 빈 폴더 `work/out/`
- (화면 검사용) `work/tools/libretro/snes9x_libretro.dll` — libretro용 snes9x 코어

## 순서
1. `cd work/tools`
2. `python build.py` → `work/out/kor.sfc`의 MD5가 README의 결과 ROM과 같아야 합니다.
3. 차분 파일: `xdelta3 -e -0 -f -s 원본.sfc out/kor.sfc Jikkyou_Powerful_Pro_Yakyuu_94_SFC_KO_v1.1.xdelta`

글꼴 판이나 Pillow 판이 다르면 글자 모양이 조금 달라져 MD5가 다를 수 있습니다.

## 파일
- `text2.py`, `text2b.py` — 문구, 수비 위치, 패스워드, 스태프롤, 경기 화면 글자
- `roster.py`, `names_ko.py` — 선수 이름과 이름 글꼴
- `g4.py`, `g4t.py`, `g4e.py`, `graph2.py`, `big.py` — 그림 글자와 엔딩
- `spr2.py` — 스프라이트 글자, `title.py` — 타이틀 자막
- `core.py`, `klz.py`, `lists.py`, `maps.py`, `wid.py` — 원본 자료 읽기, 압축, 배치
- `dis65.py`, `asm65.py` — 65816 역어셈블러와 어셈블러
- `emu.py`, `lib.py`, `walk.py`, `play.py`, `flow.py`, `endv.py`, `pwr.py` — 화면 없는 에뮬레이터 검사 도구

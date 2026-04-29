[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/K3E5HMep)
# [26Sp] DB / Assignment 2

## 과제

1. [20pt] 코드 제출

    * 기본 점수
    * 단, 뭐라도 push하여 채점 확인 후, 0점이라도 받을 것

2. [30pt] 구현

    * GitHub Classroom의 자동 채점 점수 기준, 비율로 환산 (총 6개의 테스트 케이스)
    * [각 5pt] 각 SQL문 구현

3. [30pt] 최적화

    * 최적화 정도에 따라 점수 부여 (상대평가)
    * **동일 환경**에서 수동 채점

4. [20pt] LaTeX 형식으로 보고서 작성

    * LaTeX 형식의 보고서는 e-Campus의 강의자료실 매뉴얼 참고
    * 코드를 설명하기보단 이해, 전략, 구현 과정에 생긴 문제점과 해법 등에 대한 **개인적인 내용**을 작성
    * 전체적인 내용을 종합하여 채점
    * 보고서도 가능한 생성형 AI의 도움을 받지 말 것 (간략하게만 작성)
    * **1페이지 제한** (초과시 감점), PDF 파일만 e-Campus에 제출

## 문제

**권고**: AI 사용 금지는 물론 아니지만, 이 과제는 무척이나 쉽기 때문에, **AI의 도움 전혀 없이, 모두 직접 구현해보기를 추천**합니다. 너무 쉬워서, AI를 사용하게 되면 직접 코딩하는 부분이 **한 줄도** 없게 될 수도 있습니다. 그러면 배워가는게 하나도 없게 됩니다.

챗봇 **하우하우**를 구현해보자. 하우하우는 2016년에 만들어진 RDB 기반의 챗봇이다.

![하우하우 트위터](others/twitter.png)

![하우하우 슬랙](others/slack.png)

이 과제에서 하우하우는 영화 자막 데이터인 Open Subtitles 데이터셋 중 한국어 데이터를 사용한다 ([참고 링크](https://github.com/hyunwoongko/nlp-datasets)).

영화 자막에서 앞뒤의 대사를 질문-답변 관계로 생각하여, 사용자의 입력에 대해 가장 가까운 질문을 찾고, 그에 대응되는 답변을 반환하는 방식으로 구현한다.

예를 들어, 다음과 같은 대사가 있다고 하자:

* "스미스씨, 어디갔어요?"
* "바다에 갔어"

사용자 입력이 "스미스씨, 어디?"라면, 이 문장과 가장 가까운 "스미스씨, 어디갔어요?"를 찾아서, 대응된 "바다에 갔어"를 출력하는 방식이다.

결국, 입력-출력 경우의 수를 가능한 많이 준비해서, 가능한 그럴듯한 대답을 내는 챗봇으로, LLM에 비하면 매우 원시적인 모습이지만, 과거에는 이와 같은 방식으로 구현된 심심이라는 챗봇 프로그램이 크게 유행하기도 했다.

이러한 챗봇을 구현하기 위해서는 이른바 full-text engine이 필요하다. 이를 RDB만 사용해서 구현해보자.

---

### 토큰화

질문에 해당하는 문장은 [Open Korean Text](https://konlpy.org/en/latest/api/konlpy.tag/#okt-class) 라이브러리를 이용해서 형태소 분석과 정규화를 통해 토큰화를 한다.

```python
from engine.chat import Chat

chat = Chat()
terms = chat.tokenize("스미스씨, 어디갔어요?")

print(' '.join(terms))
```

```text
스미스/N 씨/S ,/P 어디/N 가다/V ?/P
```

---

### 포스팅

토큰화가 되었다면, 이제 `스미스/N`, `씨/S` 등이 포함된 문장들을 차례로 검색해서, 해당 질문에 대응되는 답변을 찾으면 되지만, SQL에서 부분 문자열을 검색하는 것은 다소 비싼 연산이다 (꼭 그런것은 아니지만, 여기서는 그렇다고 가정하자).

따라서 우리는 여기서 **포스팅**이라는 개념을 사용할 것이다. 우선 `document` 테이블을 정의하자.

테이블 `document` 정의:

* `id`: 큰 정수, 고유 번호를 의미
* `question`: 긴 문자열, 질문 텍스트를 의미
* `answer`: 긴 문자열, 답변 텍스트를 의미

그리고 아래와 같은 레코드가 들어있다고 가정하자.

테이블 `document` 레코드 예시:

```python
(1, "스미스/N 씨/S ,/P 어디/N 가다/V ?/P", "바다에 갔어")
(2, "윌/N 스미스/N", "그래")
...
```

`스미스/N`, `씨/S`와 같은 단어가 `1`번 레코드의 `question` 필드에 포함되어있다는 사실을 미리 알고 있다면 편할 것이다!

이러한 정보를 `posting` 테이블을 사용해서 표현해보자.

테이블 `term` 정의:

* `id`: 큰 정수, 고유 번호를 의미
* `content`: 문자열 (최대 길이 20), 단어 텍스트를 의미

테이블 `term` 레코드 예시:

```python
(1, "스미스/N")
(2, "씨/S")
...
```

테이블 `posting` 정의:

* `document_id`: 큰 정수, `document`의 고유 번호를 의미
* `term_id`: 큰 정수, `term`의 고유 번호를 의미
* `tf`: 정수, 질문 텍스트에 단어 텍스트가 몇번 등장했는지

테이블 `posting` 레코드 예시:

```python
(1, 1, 1)
(1, 2, 1)
...
```

이제 각 `term`에 대해, 어떤 `document`에 등장하는지를 아주 빠르게 검색할 수 있다.

---

### 검색

`posting`이 준비되어있다면, 아래와 같은 절차로 답변을 얻을 수 있다.

1. 입력 문장 $q$를 토큰화하여 $n$개의 단어 얻기
2. 각 단어에 대해, `term` 테이블에서 `term.content`를 조회하여 대응되는 `term.id` 목록 얻기.
3. 각 `term.id`에 대해, `posting` 테이블에서 `posting.term_id`를 조회하여 대응되는 `document.id` 목록 얻기.
4. 각 `document.id`에 대해, `document` 테이블에서 `document.id`를 조회하여 대응되는 `document.question`과 `document.answer` 얻기.
5. 각 `document`에 대해, $q$와 `document.question`을 비교하여 유사한 상위 $k$개만 남기기.
6. $k$개의 후보 중 랜덤한 `document`의 `document.answer`를 답변으로 반환.

---

### 구현

`backend/engine/sql/` 폴더 아래에 있는 각 `.sql` 파일을 아래 설명에 맞게 완성하면 된다. 나머지 부분은 모두 미리 구현되어있다.

SQL은 PostgreSQL 호환이 기준이지만, 의미적 호환성을 기준으로 채점되고 작동한다.

* 예시: `BIGINT`, `INT`는 정수 계열, `TEXT`, `VARCHAR`는 문자열 계열로, 계열만 맞으면 통과.

#### `1-create-table-document.sql`

아래의 필드들로 이뤄진 테이블 `document`를 생성하시오.

* `id`: 큰 정수
* `question`: 긴 문자열
* `answer`: 긴 문자열

#### `2-create-table-term.sql`

아래의 필드들로 이뤄진 테이블 `term`을 생성하시오.

* `id`: 큰 정수
* `content`: 문자열 (최대 길이 20)
* `df`: 정수

#### `3-create-table-posting.sql`

아래의 필드들로 이뤄진 테이블 `posting`을 생성하시오.

* `document_id`: 큰 정수
* `term_id`: 큰 정수
* `tf`: 정수

#### `4-select-from-term.sql`

`term` 테이블에서 `content`가 입력 `%s`와 같은 레코드의 `id`를 구하시오.

입력 부분은 파이썬이 처리하며, SQL에서는 `%s`로 표현하면 된다.

* 예시:

```SQL
SELECT id FROM term WHERE content = %s;
```

#### `5-select-from-posting.sql`

`posting` 테이블에서 `term_id`가 입력 `%s`와 같은 레코드의 `document_id`를 구하시오.

#### `6-select-from-document.sql`

`document` 테이블에서 `id`가 입력 `%s`와 같은 레코드의 `question`, `answer`를 구하시오.

---

### 환경 설정

* [Docker](https://www.docker.com/) 설치 필요

---

### 데이터 로드

데이터셋은 크기별로 두가지가 준비되어있다. 각 파일을 `shared/datafiles/` 아래에 둬야한다.

* dev 데이터셋: [dev.csv.gz](https://drive.google.com/file/d/1ZoFni4Ne2gJEe5Ae1Yc-WLfu9ZFY4nzu/view?usp=sharing)
* full 데이터셋: [full.csv.gz](https://drive.google.com/file/d/12whxXne-QanOTnDsua2CXiabx89DsTJh/view?usp=sharing)

이후 다음을 실행하면 DB에 데이터를 넣을 수 있다.

* dev 데이터셋:

```bash
./scripts/load_data_dev.sh
```

* full 데이터셋:

```bash
./scripts/load_data_full.sh
```

---

### 테스트

SQL문 구현을 마치고, 데이터가 로드되었다면, 아래를 실행하여 테스트 해볼 수 있다.

#### 터미널 채팅

```bash
./scripts/run_interactive.sh
```

종료는 `ctrl+c`.

#### 웹 채팅

```bash
docker compose --env-file ./.env.dev --file ./compose/dev.yml up --build
```

이후 브라우저에 들어가서 `localhost`에 접속하면 웹에서 채팅을 해볼 수 있다.

종료는 터미널에서 `ctrl+c`. 종료 후에는 반드시 `down` 해줄 것.

```bash
docker compose --env-file ./.env.dev --file ./compose/dev.yml down
```

**주의사항**: 현재 세팅은 개발환경이기 때문에, 혹시라도 이 상태 그대로 서비스 배포를 하지 말 것. 만약 원한다면, `dev.md`를 참고해서 프로덕션 환경으로 배포할 것.

#### 벤치마크

전체적인 성능을 측정해준다. 유사도는 높을수록, 지연시간은 낮을수록 좋다.

```bash
./scripts/run_benchmark.sh
```

#### 디버깅

`backend/engine/run_debug.py`를 원하는대로 수정 한 후:

```bash
./scripts/run_debug.sh
```

---

### 최적화

현재 상태로는 채팅 속도가 무척이나 느릴 것이다. 이를 최적화 해보자.

full 데이터셋 기준으로, 벤치마크를 실행했을 때 유사도를 0.39 정도로 유지하면서 지연시간이 300 이하로 나오면 성공이다 (컴퓨터 성능에 따라 조금 다를 수 있음). 참고로 잘 최적화 하면 맥미니 기준 150 이하도 나온다.

참고로 벤치마크는 실제 채점 시 사용되는 코드와 거의 유사하며, 채점은 동일한 환경에서, 더 많은 횟수로, 가능한 공정하게 평가된다. 자세한 최적화 관련 채점 결과 내역은 공개되지 않는다.

```bash
./scripts/load_data_full.sh
./scripts/run_benchmark.sh
```

#### 힌트1: 인덱스 추가

`backend/engine/sql/` 아래에 있는 다음의 파일들을 수정:

* `create-index-document.sql`
* `create-index-posting.sql`
* `create-index-term.sql`

**주의:** 만일 이 부분을 수정했다면, 데이터 로드를 다시 해줘야한다.

#### 힌트2: 쿼리 최적화

* 필요에 따라 `backend/engine/sql/` 아래에 SQL 파일들을 자유롭게 추가해서 사용
* **주의:** 기존 SQL 파일들은 자동채점 대상이기 때문에, 반드시 새로운 이름으로 만들 것
* 다른 부분들을 수정하면 채점이 제대로 되지 않을 수 있으니 주의

`backend/engine/chat.py`의 다음의 코드를 수정:

* `get_tids_from_terms` 함수
* `search_dids_from_tids` 함수
* `get_qa_pairs_from_dids` 함수

---

## 기타

그 외 디테일은 코드 분석을 통해서 알아낼 것.

최적화를 충분히 잘 해도, 여전히 실제 서비스에 올리기엔 느리다는 느낌이 들 것이다. 이 부분은 levenshtein 거리 계산이 생각보다 느리다는 점, 토크나이저가 무척 느리다는 점 때문인데, 실무에서는 이러한 부분까지 신경을 써야한다. 아마 실제로는 [Lucene](https://lucene.apache.org/)이나 [ElasticSearch](https://www.elastic.co/elasticsearch)를 쓰게 될텐데, 이 과제는 이러한 full-text engine들의 초창기 모습을 구현한 셈이 된다.

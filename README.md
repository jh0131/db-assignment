[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/dGU9ue7c)
# [26Sp] DB / Assignment 1

---

## 과제

1. [20pt] 코드 제출

    * 기본 점수
    * 단, 뭐라도 push하여 채점 확인 후, 0점이라도 받을 것

2. [60pt] 구현

    * GitHub Classroom의 자동 채점 점수 기준, 비율로 환산 (총 20개의 테스트 케이스)
    * [각 3pt] 각 SQL문 구현

3. [20pt] LaTeX 형식으로 보고서 작성

    * LaTeX 형식의 보고서는 e-Campus의 강의자료실 매뉴얼 참고
    * 코드를 설명하기보단 이해, 전략, 구현 과정에 생긴 문제점과 해법 등에 대한 **개인적인 내용**을 작성
    * 전체적인 내용을 종합하여 채점
    * 보고서도 가능한 생성형 AI의 도움을 받지 말 것 (간략하게만 작성)
    * **1페이지 제한** (초과시 감점), PDF 파일만 e-Campus에 제출

---

## 실습

PostgreSQL을 직접 사용해보자.

직접 설치해도 되지만, 환경과 무관하게 사용할수 있도록, 그리고 실제로도 많이 쓰이는 형태로 해볼 수 있도록, [Docker](https://www.docker.com/)를 사용해서 실습을 진행한다.

보안상 큰 문제가 되겠지만, 우선 아래 설정으로 PostgreSQL을 실행할 것이다:

* 사용자 이름: postgres
* 비밀번호: postgres
* 사용할 DB 이름: postgres
* 연결 포트: 5432

실제 DB 데이터를 어딘가에 저장해야하는데, 지금은 [Docker Volume](https://docs.docker.com/engine/storage/volumes/)에 저장해두자. 참고로 docker image나 volume이 꽤 용량을 차지하기 때문에, 과제가 끝나면 (안쓸거라면) 정리해주는것이 좋다.

여기까지의 세팅이 모두 `compose.yml` 파일 안에 담겨있다. [Docker Compose](https://docs.docker.com/compose/)는 여러개의 docker container들을 편리하게 관리할 수 있게 해주는 도구다.

### 1. DBMS 실행

아래 명령어를 실행하면, `compose.yml` 파일에 있는 세팅을 사용해서 docker container를 띄울 수 있다:

```bash
docker compose up
```

실행해보면 뭔가 복잡한 메시지가 뜨는데, 마지막에 "database system is ready to accept connections"라고 뜨면 성공이다.

### 2. DBMS 종료

`up` 결과를 확인 했다면, `ctrl+c`를 눌러서 종료하면 된다. 이건 강제종료인데, 강제종료 후엔 아래 명령어로 명시적으로 docker container를 내려주는게 좋다:

```bash
docker compose down
```

### 3. DBMS 접속

이제 PostgreSQL의 터미널에 접속해보자. 정확히는 REPL(read-eval-print loop)인데, SQL이나 PostgreSQL 명령어를 한 줄씩 실행해볼 수 있는 환경이다.

아래 명령어를 쳐서 docker container를 띄우고, 그 안에 들어가서 `psql` 명령어를 실행하도록 할 수 있다:

```bash
docker compose up -d
docker compose exec db psql -U postgres -d postgres
```

지금은 container라던가 image, volume, network 등을 자세히 이해하지 못해도 괜찮다. 참고로 위 명령어는 `compose.yml` 세팅으로 docker container를 백그라운드(detach) 모드로 띄우고, 그 후에 `db`라는 이름을 가진 service의 container에 직접 실행(exec)을 하는 명령어다. 실행하고자 하는 내용이 `psql -U postgres -d postgres`인데, 이는 사용자 명이 `postgres`고 사용하고자 하는 DB가 `postgres`인 채로 PostgreSQL REPL을 실행하라는 뜻이다.

참고로 1번 과정을 건너 뛰었다면, 가끔 오류가 날때가 있다. DB 데이터가 없으면 만들어야하는데, 만드는 동안 접속을 해버리는 경우다. `run_test.sh`에는 이를 방지하기 위해 기다려주는 코드가 있다. 이러한 방식을 일반적으로 healthcheck라고 한다.

성공했다면 터미널이 아래와 같이 바뀔 것이다:

```bash
postgres=#
```

### 4. SQL 실행

#### 4.1 SQL 테스트

간단한 SQL을 실행해보자. REPL에서 아래와 같이 입력하면, 뭔가 1이라는 값이 있는, 1개의 row로 구성된 결과를 얻을 수 있다:

```sql
SELECT 1;
```

#### 4.2 DB 확인

우리가 지정한 DB 이름은 `postgres`였으니, 해당하는 DB가 잘 생성되었는지도 확인해보자.

```sql
SELECT datname FROM pg_database;
```

결과 중 `postgres`가 있다면 성공이다.

#### 4.3 테이블 생성

이제 간단한 테이블을 하나 만들어보자:

```sql
CREATE TABLE test (ID VARCHAR(5), content VARCHAR(20));
```

잘 만들어졌는지 확인하기 위해, PostgreSQL 전용 특수 명령어를 사용해보자:

```sql
\dt
```

`Name`이 `test`인 테이블이 있다면 성공이다.

#### 4.4 데이터 삽입

생성한 테이블에 간단한 데이터를 삽입해보자:

```sql
INSERT INTO test VALUES ('1', 'test');
INSERT INTO test VALUES ('2', 'test');
```

#### 4.5 데이터 조회

방금 삽입한 데이터가 잘 들어갔는지 `SELECT` 문을 활용하여 조회해보자:

```sql
SELECT ID, content FROM test;
```

두 데이터 모두 확인이 되면 성공이다.

### 5. 실습 종료

실습을 마친 후에는 `ctrl+c` 혹은 `ctrl+d`를 입력해서 종료시키면 되고, 앞서 말했듯 docker container를 내려주는것이 좋다.

```bash
docker compose down
```

추가로, DBMS 프로그램을 종료한다고 해도 데이터가 사라지는것은 아니기 때문에, 다시 켜서 접속하면 위에서 생성한 테이블이나 데이터는 유지가 된다. 이를 초기화 하고 싶다면 `TRUNCATE TABLE`(초기화)이나 `DROP TABLE`(삭제)을 사용해야한다:

```sql
TRUNCATE TABLE test;
```

```sql
DROP TABLE IF EXISTS test;
```

docker image나 volume의 용량이 신경쓰인다면, `docker image ls`나 `docker volume ls`로 확인 후, `docker image rm`, `docker volume rm`으로 대상을 삭제해주면 된다:

```bash
docker image rm postgres:16
```

```bash
docker volume rm db-assignment-gym_db-data
```

이제 언제든 사용해볼 수 있는 DBMS가 생겼으니, 자유롭게 SQL을 테스트해가며 과제를 진행하자.

---

## 문제

**권고**: AI 사용 금지는 물론 아니지만, 이 과제는 무척이나 쉽기 때문에, **AI의 도움 전혀 없이, 모두 직접 구현해보기를 추천**합니다. 너무 쉬워서, AI를 사용하게 되면 직접 코딩하는 부분이 **한 줄도** 없게 될 수도 있습니다. 그러면 배워가는게 하나도 없게 됩니다.

아래 각 문항에 대해, 설명에 맞는 SQL문을 `sql/` 안에 있는 해당 파일에 작성하시오.

### `1-create-account.sql`

아래의 필드들로 이뤄진 사용자 테이블 `account`를 생성하시오.

* `aid`: 사용자의 ID, 정수, 기본키
* `aname`: 사용자의 이름, 최대 20글자의 가변 길이 문자열, null 불허

### `2-create-post.sql`

아래의 필드들로 이뤄진 포스트 테이블 `post`를 생성하시오.

* `pid`: 포스트의 ID, 정수, 기본키
* `aid`: 포스트를 작성한 사용자, `account` 테이블 외래키, 참조 대상 삭제시 같이 삭제
* `content`: 포스트의 내용, 최대 140글자의 가변 길이 문자열

### `3-create-likes.sql`

아래의 필드들로 이뤄진 좋아요 정보 테이블 `likes`를 생성하시오.

* `pid`: 좋아요 대상 포스트, `post` 테이블 외래키, 참조 대상 삭제시 같이 삭제
* `aid`: 좋아요 하는 사용자, `account` 테이블 외래키, 참조 대상 삭제시 같이 삭제
* 기본키: `(pid, aid)`

### `4-create-follows.sql`

아래의 필드들로 이뤄진 팔로우 정보 테이블 `follows`를 생성하시오.

* `follower`: 팔로우 하는 사용자, `account` 테이블 외래키, 참조 대상 삭제시 같이 삭제
* `followee`: 팔로우 대상 사용자, `account` 테이블 외래키, 참조 대상 삭제시 같이 삭제
* 기본키: `(follower, followee)`
* 자기 자신은 팔로우 불가능 제약

### `5-insert-account.sql`

테이블 `account`에 아래의 튜플들을 삽입하시오.

|aid|aname|
|---|---|
|1|Alice|
|2|Bob|

### `6-insert-post.sql`

테이블 `post`에 아래의 튜플들을 삽입하시오.

|pid|aid|content|
|---|---|---|
|1|1|Alice Content|
|2|2|Bob Content|

### `7-insert-likes.sql`

테이블 `likes`에 아래의 튜플들을 삽입하시오.

|pid|aid|
|---|---|
|1|2|
|2|1|

### `8-insert-follows.sql`

테이블 `follows`에 아래의 튜플들을 삽입하시오.

|follower|followee|
|---|---|
|1|2|
|2|1|

### `9-select-post.sql`

1번 사용자가 작성한 포스트들의 ID와 내용을 모두 가져오시오 (포스트 ID 역순).

### `10-select-account.sql`

사용자별로 이름과 팔로잉 수, 팔로워 수를 구해서 모두 가져오시오 (사용자 ID 순).

### `11-select-post.sql`

포스트별로 ID, 내용, 포스트를 작성한 사용자의 이름, 포스트가 받은 좋아요 수를 구해서 모두 가져오시오 (포스트 ID 역순).

### `12-select-account.sql`

포스트를 2개 이상 작성한 사용자의 ID와 이름을 모두 가져오시오 (사용자 ID 순).

### `13-select-post.sql`

1번 사용자가 좋아요 한 포스트의 ID와 내용을 모두 가져오시오 (포스트 ID 역순).

### `14-select-post.sql`

포스트별로 ID, 그리고 내용이 짧은지 알려주는 `is_short`를 가져오시오 (포스트 ID 역순). 단, `is_short`는 포스트의 내용이 10자 미만이면 1, 10자 이상이면 0인 정수다.

### `15-select-post.sql`

1번 사용자가 팔로우 중인 사용자들이 작성한 포스트의 ID와 내용을 모두 가져오시오 (포스트 ID 역순).

### `16-drop-post.sql`

테이블 `post`를 삭제하시오.

### `17-update-account.sql`

1번 사용자의 이름을 `'test'`로 변경하시오.

### `18-delete-account.sql`

1번 사용자를 삭제하시오.

### `19-create-view.sql`

사용자의 ID, 이름, 그리고 팔로워 수를, 팔로워 수가 많은 순으로 보여주는 뷰 `top_account`를 생성하시오 (팔로우 수가 동일하면 사용자 ID 순).

### `20-select-account.sql`

1번 사용자가 팔로우 중인 사용자들이 공통으로 팔로우 중인 사용자와 그 공통 팔로워 수를, 공통 팔로워 수로 내림차순 정렬하여 가져오시오 (일명 "팔로우 할 사람 추천", 공통 팔로워 수가 동일하면 사용자 ID 순).

---

## 테스트

아래 명령어를 실행해서 테스트 해볼 수 있다. `test.py` 코드를 적절히 고쳐서 사용할 것.

```bash
./run_test.sh
```

---

## 제한

* 시간 제한: 5초
* 메모리 제한: 128MB

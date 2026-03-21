# 개발자용 문서

이 코드 베이스를 개인 프로젝트에 활용하고 싶은 경우, [pocket-galaxy](https://github.com/theeluwin/pocket-galaxy) 프로젝트와 아래 문서를 참고할 것.

## Development

### Backend

#### 개발 축약 명령어

```bash
dev() {
    docker compose --env-file ./.env.dev --file ./compose/dev.yml "$@"
}
```

#### 개발 서버 빌드

```bash
dev build
```

#### 개발 서버 실행

```bash
dev up --build
```

#### 개발 서버 끄기

```bash
dev down
```

### Frontend

#### 로컬 환경 설치

```bash
cd ./frontend/
npm install
```

#### 패키지 업데이트

```bash
dev run --rm frontend npm audit fix
```

## Production

### Domain

수정해야 할 곳

* `.env.prod`
* `frontend/index.html`
* `confs/prod.conf`
* `frontend/package.json`
* `frontend/package-lock.json`
* `frontend/src/constants.ts`

### Deployment

#### 배포 축약 명령어

```bash
prod() {
    docker compose --env-file ./.env.prod --file ./compose/prod.yml "$@"
}
```

#### 배포 서버 실행

```bash
prod up --build --detach
```

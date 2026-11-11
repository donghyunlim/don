# auth-svc

사내 관리자 도구의 인증 서비스다(인증 문자, 로그인). 운영에서는 gunicorn 워커 4개로 실행한다(`deploy/gunicorn.conf.py`). 파이썬 3.11, 외부 패키지 없음.

검사: `python3 -m unittest discover -s tests`

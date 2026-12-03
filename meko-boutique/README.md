# Meko Boutique

Ứng dụng Flask của đội dùng HTTP. Trong Ansible, Waitress phục vụ ứng dụng ở `127.0.0.1:8080` và Apache chuyển tiếp yêu cầu từ cổng `80`.

## Cài dependencies

```bash
python3 -m pip install -r requirements.txt
```

## Chạy app

```bash
TEAM_ID=team1 MEKO_DATA=/var/lib/meko-boutique HOST=127.0.0.1 PORT=8080 MEKO_STAFF_PASSWORD='<staff-password>' python3 app.py
```

`lifecycle.py` nằm cùng thư mục với `app.py` vì các controller import mô-đun này.

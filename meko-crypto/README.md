# Meko Crypto

Ứng dụng TCP line-JSON cung cấp ba thử thách, mỗi thử thách chạy thành một dịch vụ riêng.

| Thử thách | Cổng mặc định |
| --- | ---: |
| Curveball | 9011 |
| Padding Oracle | 9012 |
| ECDSA Nonce | 9013 |

## Cài dependencies

```bash
python3 -m pip install -r requirements.txt
```

## Chạy dịch vụ

Tạo cấu hình riêng của đội với `team`, `data_dir`, `patched` và `admin_token`, sau đó chạy mỗi dịch vụ bằng cùng tệp cấu hình:

```bash
python3 service.py --service curveball --config /etc/meko-crypto/service.json --host 10.90.0.11
python3 service.py --service padding_oracle --config /etc/meko-crypto/service.json --host 10.90.0.11
python3 service.py --service ecdsa_nonce --config /etc/meko-crypto/service.json --host 10.90.0.11
```

Ansible tạo cấu hình và systemd units riêng cho từng VM đội.

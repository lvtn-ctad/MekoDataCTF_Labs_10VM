# MekoDataCTF Full Rounds 10VM

Sandbox có 10 VM đội Kali, một VM Debian `checker` và một router `gateway`. Các đội `team1` đến `team10` dùng dải `10.90.0.11`–`10.90.0.20`. `checker` dùng `10.90.0.30` và router dùng `10.90.0.1`.

| Tệp | Công dụng |
| --- | --- |
| `topology.yml` | Topology CyberRangeCZ và nhóm Ansible `mekoteams` |
| `inventory-mekodatactf-10vm.yml` | Inventory khi chạy Ansible thủ công từ máy có đường tới LAN |
| `provisioning/playbook.yml` | Điểm vào CyberRangeCZ để chuẩn bị cả VM đội và VM checker |
| `provisioning/prepare-meko-teams.yml` | Gói hệ điều hành, cấu hình TCP và tài khoản SSH riêng của các đội |
| `provisioning/prepare-meko-checker.yml` | Môi trường Python trên VM checker |
| `app/` | Web MVC theo bố cục Full Rounds, gồm mã gốc từ `team1`, lifecycle và dependencies |
| `round2/crypto_ad/` | Dịch vụ Crypto theo bố cục vòng 2 của Full Rounds, gồm thử thách từ `team1`, runtime và dependencies |
| `provisioning/install-meko-web.yml` | Cài app Web và Apache reverse proxy cho vòng 1 |
| `provisioning/round2.yml` | Cài ba systemd services Crypto AD cho vòng 2 |
| `provisioning/round-1-check-meko-boutique.yml` | Kiểm tra `GET /health` trên HTTP 80 và đối chiếu tên đội |
| `provisioning/round-2-check-meko-crypto.yml` | Kiểm tra kết nối TCP trên 9011–9013 |

Giữ tên `topology.yml` và `provisioning/playbook.yml` để CyberRangeCZ tìm đúng tệp. Nền tảng tạo inventory riêng từ topology. [Cấu trúc Sandbox Definition](https://docs.platform.cyberrange.cz/user-guide-advanced/sandboxes/sandbox-definition/) · [Sandbox Provisioning](https://docs.platform.cyberrange.cz/user-guide-advanced/sandboxes/sandbox-provisioning/)

Các play cài đặt chọn trực tiếp `team1` đến `team10` theo tên host, nên chạy được với inventory do Sandbox tạo trước khi đổi tên nhóm. Hai play kiểm tra đối chiếu đủ 10 tên đội trong inventory.

## Chuẩn bị VM

Với inventory thủ công, tài khoản quản trị mặc định là `debian` và cần quyền `become` trên các VM. Nếu cấp SSH riêng cho học viên, đặt `meko_team_public_key` trong `provisioning/host_vars/teamN.yml` cho từng đội. Playbook tạo tài khoản đội với mật khẩu khóa và thêm khóa công khai đã cấp.

```bash
ansible-playbook -i inventory-mekodatactf-10vm.yml provisioning/playbook.yml --list-hosts
ansible-playbook -i inventory-mekodatactf-10vm.yml provisioning/playbook.yml
```

## Cài và kiểm tra dịch vụ

Entry point chính chạy theo thứ tự: chuẩn bị 10 VM đội, chuẩn bị VM checker, cài ứng dụng và cấu hình systemd, rồi kiểm tra dịch vụ từ từng VM đội và từ checker. Dịch vụ dùng HTTP 80 cho Boutique và TCP 9011–9013 cho Crypto.

```bash
ansible-playbook -i inventory-mekodatactf-10vm.yml provisioning/playbook.yml --list-hosts
ansible-playbook -i inventory-mekodatactf-10vm.yml provisioning/playbook.yml
```

### Kiểm tra khi dùng cổng Full Rounds

Khi cài đặt từ entry point, hai kiểm tra chạy sau bước khởi động dịch vụ. Có thể chạy lại riêng hai playbook này sau khi cập nhật dịch vụ. Boutique cần trả `status: ok`, `service: meko-boutique` và `team` bằng tên VM tại `/health`. Crypto được kiểm tra từng cổng TCP.

```bash
ansible-playbook -i inventory-mekodatactf-10vm.yml provisioning/round-1-check-meko-boutique.yml
ansible-playbook -i inventory-mekodatactf-10vm.yml provisioning/round-2-check-meko-crypto.yml
```

Mỗi đội nhận cấu hình Crypto và mật khẩu khu nhân viên ngẫu nhiên riêng ở lần cài đầu. Ansible không ghi các giá trị bí mật đó vào Git. `team1/meko-crypto` có các module thử thách nhưng thiếu bộ khởi chạy `service.py` và `protocol.py`. Hai tệp này cùng mô-đun `lifecycle.py` của Web được lấy từ `rounds_crypto_web.zip`. Mã ứng dụng và các thử thách từ `team1` được giữ nguyên. Cây mã nguồn và các đường dẫn triển khai theo bố cục `app/` và `round2/crypto_ad/` của Full Rounds 6 VM.

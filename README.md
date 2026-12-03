# MekoDataCTF Full Rounds 10VM

Sandbox có 10 VM đội Kali, một VM Debian `checker` và một router `gateway`. Các đội `team1` đến `team10` dùng dải `10.90.0.11`–`10.90.0.20`. `checker` dùng `10.90.0.30` và router dùng `10.90.0.1`.

| Tệp | Công dụng |
| --- | --- |
| `topology.yml` | Topology CyberRangeCZ và nhóm Ansible `meko_teams` |
| `inventory-mekodatactf-10vm.yml` | Inventory khi chạy Ansible thủ công từ máy có đường tới LAN |
| `provisioning/playbook.yml` | Điểm vào CyberRangeCZ để chuẩn bị cả VM đội và VM checker |
| `provisioning/prepare-meko-teams.yml` | Gói hệ điều hành, cấu hình TCP và tài khoản SSH riêng của các đội |
| `provisioning/prepare-meko-checker.yml` | Môi trường Python trên VM checker |
| `meko-boutique/` | Mã Meko Boutique lấy từ `team1/meko-boutique`, không thay đổi nội dung dịch vụ |
| `meko-boutique-support/lifecycle.py` | Mô-đun hỗ trợ cần thiết mà thư mục Boutique nguồn đang import |
| `meko-crypto/` | Các thử thách Crypto từ `team1/meko-crypto` và bộ khởi chạy TCP, protocol của Full Rounds 6 VM |
| `provisioning/install-meko-services.yml` | Cài và bật cả hai dịch vụ trên `team1`–`team10` |
| `provisioning/round-1-check-meko-boutique.yml` | Kiểm tra `GET /health` trên HTTP 80 và đối chiếu tên đội |
| `provisioning/round-2-check-meko-crypto.yml` | Kiểm tra kết nối TCP trên 9011–9013 |

Giữ tên `topology.yml` và `provisioning/playbook.yml` để CyberRangeCZ tìm đúng tệp. Nền tảng tạo inventory riêng từ topology. [Cấu trúc Sandbox Definition](https://docs.platform.cyberrange.cz/user-guide-advanced/sandboxes/sandbox-definition/) · [Sandbox Provisioning](https://docs.platform.cyberrange.cz/user-guide-advanced/sandboxes/sandbox-provisioning/)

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

Mỗi đội nhận cấu hình Crypto và mật khẩu khu nhân viên ngẫu nhiên riêng ở lần cài đầu. Ansible không ghi các giá trị bí mật đó vào Git. Thư mục nguồn `team1/meko-crypto` chỉ có các module thử thách và công cụ checker. `service.py` và `protocol.py` cần để khởi chạy các module là bộ runtime hiện có trong `full_rounds_6_VM`. Mã thử thách Crypto và mã Boutique được sao chép nguyên trạng.

# MekoDataCTF Full Rounds 10VM

Sandbox có 10 VM đội Kali, một VM Debian `checker` và một router `gateway`. Các đội `team1` đến `team10` dùng dải `10.90.0.11`–`10.90.0.20`. `checker` dùng `10.90.0.30` và router dùng `10.90.0.1`.

| Tệp | Công dụng |
| --- | --- |
| `topology.yml` | Topology CyberRangeCZ và nhóm Ansible `meko_teams` |
| `inventory-mekodatactf-10vm.yml` | Inventory khi chạy Ansible thủ công từ máy có đường tới LAN |
| `provisioning/playbook.yml` | Điểm vào CyberRangeCZ để chuẩn bị cả VM đội và VM checker |
| `provisioning/prepare-meko-teams.yml` | Gói hệ điều hành, cấu hình TCP và tài khoản SSH riêng của các đội |
| `provisioning/prepare-meko-checker.yml` | Môi trường Python trên VM checker |
| `provisioning/round-1-check-meko-boutique.yml` | Kiểm tra `GET /health` trên HTTP 80 và đối chiếu tên đội |
| `provisioning/round-2-check-meko-crypto.yml` | Kiểm tra kết nối TCP trên 9011–9013 |

Giữ tên `topology.yml` và `provisioning/playbook.yml` để CyberRangeCZ tìm đúng tệp. Nền tảng tạo inventory riêng từ topology. [Cấu trúc Sandbox Definition](https://docs.platform.cyberrange.cz/user-guide-advanced/sandboxes/sandbox-definition/) · [Sandbox Provisioning](https://docs.platform.cyberrange.cz/user-guide-advanced/sandboxes/sandbox-provisioning/)

## Chuẩn bị VM

Với inventory thủ công, tài khoản quản trị mặc định là `debian` và cần quyền `become` trên các VM. Nếu cấp SSH riêng cho học viên, đặt `meko_team_public_key` trong `provisioning/host_vars/teamN.yml` cho từng đội. Playbook tạo tài khoản đội với mật khẩu khóa và thêm khóa công khai đã cấp.

```bash
ansible-playbook -i inventory-mekodatactf-10vm.yml provisioning/playbook.yml --list-hosts
ansible-playbook -i inventory-mekodatactf-10vm.yml provisioning/playbook.yml
```

## Kịch bản dịch vụ

Sau bước chuẩn bị VM, chạy playbook của kịch bản với cùng inventory và dùng `hosts: meko_teams` cho các tác vụ trên 10 đội. Các gói ứng dụng, cấu hình cổng, desktop nếu cần và quy trình kiểm tra riêng thuộc playbook của kịch bản.

### Kiểm tra khi dùng cổng Full Rounds

Chạy hai playbook sau khi các bản dịch vụ đã vá được cài trên VM đội. Mỗi bản Boutique cần trả `status: ok`, `service: meko-boutique` và `team` bằng tên VM tại `/health`. Kiểm tra Crypto xác nhận cổng đang lắng nghe. Cấu hình cổng nằm trong `provisioning/group_vars/all.yml`.

```bash
ansible-playbook -i inventory-mekodatactf-10vm.yml provisioning/round-1-check-meko-boutique.yml
ansible-playbook -i inventory-mekodatactf-10vm.yml provisioning/round-2-check-meko-crypto.yml
```

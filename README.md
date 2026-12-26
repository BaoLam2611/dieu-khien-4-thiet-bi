# Điều khiển 4 thiết bị (ON / OFF) - Python + PyQt5

Đồ án cá nhân: giao diện điều khiển bật/tắt 4 thiết bị (Đèn, Quạt, Điều hòa, Máy bơm).
Chạy được ngay, không cần phần cứng (chế độ mô phỏng).

## Chạy
```
cd Device_Control          (thư mục có main.py)
pip install -r requirements.txt
python main.py
```

## Tầng 1 - yêu cầu của đề
- 4 thẻ thiết bị, mỗi thẻ có **icon đổi theo trạng thái** (đèn sáng + tỏa tia, quạt quay, điều hòa thổi gió lạnh, máy bơm chảy nước),
  **công tắc ON/OFF** có hiệu ứng trượt, nhãn trạng thái đổi màu, viền thẻ sáng lên khi bật.
- Bấm vào công tắc **hoặc** vào icon đều bật/tắt được.
- Nút **Bật tất cả / Tắt tất cả**, và tổng quan "x/4 thiết bị đang bật".
- Một lớp `DeviceCard` được dùng lại cho cả 4 thiết bị (không copy-paste).

## Tầng 2 - chức năng thêm
| Chức năng | Cách dùng |
|---|---|
| Nhật ký thao tác | Khung bên phải, ghi giờ, thiết bị, hành động và nguồn (Thủ công / Phím tắt / Hẹn giờ / Kịch bản) |
| Hẹn giờ | Nút "Hẹn giờ" trên mỗi thẻ: chọn bật hoặc tắt sau N giây/phút/giờ, có đếm ngược, bấm "Hủy hẹn giờ" để hủy |
| Kịch bản | "Về nhà" (bật đèn, quạt), "Đi ngủ" (tắt hết, giữ nguyên điều hòa), "Rời nhà" (tắt tất cả). Sửa trong `core/devices.py` |
| Thống kê điện năng | Thời gian bật, Wh/kWh và tiền điện của từng thiết bị + tổng; chỉnh giá điện; "Tốc độ demo" x60/x600 để thấy số liệu thay đổi nhanh khi thuyết trình |
| Lưu trạng thái | `data/state.json`: mở lại app vẫn đúng trạng thái, hẹn giờ còn hiệu lực và số liệu điện năng của lần trước |
| Phím tắt | `1`-`4` bật/tắt thiết bị, `Ctrl+1/2/3` kịch bản |

## Cấu trúc code
| File | Vai trò |
|---|---|
| `core/devices.py` | Khai báo thiết bị (tên, công suất, màu) và kịch bản - muốn đổi thiết bị chỉ sửa file này |
| `core/controller.py` | **Bộ não**: trạng thái, bật/tắt, hẹn giờ, kịch bản, điện năng, lưu/nạp. Không chứa code giao diện |
| `core/driver.py` | Cầu nối tới thiết bị thật. Hiện là `SimDriver` (mô phỏng) |
| `ui/main_window.py` | Cửa sổ chính, thống kê, nhật ký, phím tắt |
| `ui/device_card.py` | Thẻ điều khiển một thiết bị |
| `ui/icons.py` | Icon vẽ bằng QPainter + hoạt ảnh |
| `ui/toggle.py` | Công tắc ON/OFF tự vẽ, hiệu ứng bằng QPropertyAnimation |

Ý tưởng thiết kế (hay được hỏi khi bảo vệ): giao diện **không tự đổi trạng thái** khi bấm, mà gửi yêu cầu cho `Controller`;
`Controller` gọi driver, nếu thiết bị phản hồi thì mới đổi trạng thái và phát signal `state_changed` để tất cả giao diện cập nhật.
Nhờ vậy khi nối phần cứng thật mà thiết bị không phản hồi thì giao diện không hiển thị sai.

## Nối phần cứng thật (khi có mạch)
Viết một lớp kế thừa `BaseDriver` trong `core/driver.py`, ví dụ gửi lệnh qua cổng Serial tới Arduino/ESP32 (cần `pip install pyserial`):
```python
import serial
class SerialDriver(BaseDriver):
    name = "Serial COM3"
    PINS = {"lamp": 1, "fan": 2, "ac": 3, "pump": 4}          # kênh relay tương ứng
    def __init__(self, port="COM3"):
        self.ser = serial.Serial(port, 9600, timeout=1)
    def send(self, device_id, on):
        self.ser.write(("R%d:%d\n" % (self.PINS[device_id], int(on))).encode())
        return True
```
rồi đổi `Controller(SimDriver())` thành `Controller(SerialDriver("COM3"))` trong `main.py`. (Ví dụ này chưa được thử với mạch thật.)

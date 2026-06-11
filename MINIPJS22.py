import logging

# 3.2. Cấu hình module Logging
import logging

# Cấu hình lại để ghi log ra file
logging.basicConfig(
    filename="energy_monitor.log", # Tên file log bạn muốn tạo
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__) 

# 4. Đặc tả dữ liệu (Data Model)
# Cấu trúc List chứa các Dictionary thiết bị khởi tạo mẫu
devices_list = [
    {
        "id": "M01",
        "location": "Mechanical Shop A",
        "old_index": 1000.0,
        "new_index": 4500.0,
        "status": "Normal"
    },
    {
        "id": "M02",
        "location": "Assembly Line B",
        "old_index": 5000.0,
        "new_index": 6000.0,
        "status": "Normal"
    }
]

# 2.1. Chức năng 1: Xem danh sách thiết bị giám sát
def show_devices(devices_list: list) -> None:
    """Truy vấn và hiển thị toàn bộ thiết bị dưới dạng bảng console."""
    logger.debug("Đang thực thi hàm show_devices để kiểm tra danh sách thiết bị.")
    if not devices_list:
        print("Hệ thống hiện chưa có thiết bị giám sát nào!")
        logger.error("lỗi hiện tại danh sách đang rỗng") 
        return

    # In tiêu đề bảng căn lề
    header = f"{'MÃ THIẾT BỊ':<12} | {'VỊ TRÍ PHÂN XƯỞNG':<22} | {'CHỈ SỐ CŨ':<12} | {'CHỈ SỐ MỚI':<12} | {'TRẠNG THÁI':<10}"
    print("-" * len(header))
    print(header)
    print("-" * len(header))

    for dev in devices_list:
        row = f"{dev['id']:<12} | {dev['location']:<22} | {dev['old_index']:<12.1f} | {dev['new_index']:<12.1f} | {dev['status']:<10}"
        print(row)
    print("-" * len(header))
    logger.info("[Thành công]: Hiển thị danh sách thiết bị thành công.")

# 2.2. Chức năng 2: Cập nhật chỉ số điện tiêu thụ (Check-in số liệu)
def update_indices(devices_list: list) -> None:
    """Tiếp nhận thông tin ghi nhận số liệu điện năng mới từ kỹ thuật viên."""
    logger.debug("Đang thực thi hàm update_indices.")
    
    if not devices_list:
        print("[Lỗi] (ERR-E01): Danh sách thiết bị trống!")
        logger.error("Danh sách thiết bị hiện tại đang trống") 
        return

    dev_id = input("Nhập Mã thiết bị cần cập nhật: ").strip()
    
    # Kiểm tra mã thiết bị có tồn tại
    device = None
    for d in devices_list:
        if d["id"] == dev_id:
            device = d
            break
            
    if not device:
        print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!")
        logger.error(f"[Lỗi]: Người dùng nhập mã thiết bị không tồn tại: {dev_id}")
        return

    # Bẫy lỗi nhập chỉ số cũ
    while True:
        try:
            old_idx = float(input("Nhập Chỉ số cũ: "))
            if old_idx < 0:
                raise ValueError
            break
        except ValueError:
            print("[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!")
            logger.error("[Lỗi]: Nhập sai định dạng/số âm ở chỉ số cũ.")

    # Bẫy lỗi nhập chỉ số mới (Ràng buộc biên ERR-E02, ERR-E03)
    while True:
        try:
            new_idx = float(input("Nhập Chỉ số mới: "))
            if new_idx < 0:
                raise ValueError
            if new_idx < old_idx:
                print("[Lỗi] (ERR-E02): Số liệu lỗi! Chỉ số mới không được nhỏ hơn chỉ số cũ!")
                logger.error("[Lỗi]: Chỉ số mới nhỏ hơn chỉ số cũ.")
                continue
            break
        except ValueError:
            print("[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!")
            logger.error("[Lỗi]: Nhập sai định dạng/số âm ở chỉ số mới.")

    # Cập nhật trực tiếp trên vùng nhớ
    device["old_index"] = old_idx
    device["new_index"] = new_idx
    print(f"[Thành công]: Đã check-in số liệu cho thiết bị {dev_id} thành công.")
    logger.info(f"[Thành công]: Đã check-in số liệu cho thiết bị {dev_id}.")

# 2.3. Chức năng 3: Kích hoạt trạng thái cảnh báo quá tải
def trigger_overload_alert(devices_list: list) -> None:
    """Thay đổi trạng thái vận hành sang cảnh báo nếu vượt ngưỡng an toàn."""
    logger.debug("Đang thực thi hàm trigger_overload_alert.")
    if not devices_list:
        print("[Lỗi] (ERR-E01): Danh sách thiết bị trống!")
        logger.error("Danh sách hiện tại đang trống") 
        return

    dev_id = input("Nhập Mã thiết bị cần kiểm tra quá tải: ").strip()
    
    device = None
    for d in devices_list:
        if d["id"] == dev_id:
            device = d
            break
            
    if not device:
        print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!")
        logger.error(f"[Lỗi]: Không tìm thấy mã thiết bị {dev_id} để kích hoạt cảnh báo.")
        return

    consumption = device["new_index"] - device["old_index"]
    
    # Kiểm tra nếu trạng thái đã là Overload từ trước
    if device["status"] == "Overload":
        print("[Lỗi] (ERR-E04): Thao tác bị hủy! Thiết bị này đã được kích hoạt trạng thái OVERLOAD từ trước!")
        logger.error(f"[Lỗi]: Thiết bị {dev_id} đã ở trạng thái OVERLOAD từ trước.")
        return

    # Lượng tiêu thụ vượt ngưỡng an toàn (5000 kWh)
    if consumption > 5000:
        device["status"] = "Overload"
        logger.warning(f"[Cảnh báo]: Thiết bị {dev_id} đã vượt ngưỡng tiêu thụ an toàn, chuyển sang OVERLOAD!")
        print(f"[Thành công]: Thiết bị {dev_id} đã được chuyển sang trạng thái OVERLOAD.")
    else:
        print(f"Thiết bị {dev_id} có mức tiêu thụ điện năng an toàn ({consumption:.1f} kWh). Trạng thái giữ nguyên 'Normal'.")

# 2.4. Chức năng 4: Tính tổng lượng điện & Chi phí năng lượng
def calculate_energy_financials(devices_list: list) -> tuple:
    """Tính tổng điện năng & tài chính, trả về Tuple (tong_kwh, chiet_khau, tong_tien_sau_chiet_khau)."""
    logger.debug(f"Đang tính toán chi phí năng lượng cho {len(devices_list)} thiết bị.")
    
    if not devices_list:
        return (0.0, 0.0, 0.0)

    total_kwh = 0.0
    for dev in devices_list:
        total_kwh += (dev["new_index"] - dev["old_index"])

    base_fee_per_kwh = 3000
    raw_total = total_kwh * base_fee_per_kwh

    # Quy tắc chiết khấu năng lượng
    if total_kwh >= 50000:
        discount_rate = 0.03
    else:
        discount_rate = 0.00

    final_amount = raw_total * (1 - discount_rate)
    
    return (total_kwh, discount_rate * 100, final_amount)

# Hàm điều phối chính (Menu)
def main():
    logger.info("Khởi động Hệ thống giám sát tiêu hao năng lượng.")
    while True:
        print("\n================= SMART ENERGY MONITOR =================")
        print("1. Xem danh sách thiết bị giám sát")
        print("2. Cập nhật chỉ số điện tiêu thụ (Check-in số liệu)")
        print("3. Kích hoạt trạng thái cảnh báo quá tải")
        print("4. Tính tổng lượng điện & Chi phí năng lượng")
        print("5. Thoát chương trình")
        
        try:
            choice = int(input("Vui lòng nhập lựa chọn chức năng (1-5): "))
            if choice == 1:
                show_devices(devices_list)
            elif choice == 2:
                update_indices(devices_list)
            elif choice == 3:
                trigger_overload_alert(devices_list)
            elif choice == 4:
                kwh, discount, total_money = calculate_energy_financials(devices_list)
                if kwh == 0.0:
                    print("Hệ thống chưa có dữ liệu tiêu thụ để tổng hợp.")
                else:
                    print("\n--- BÁO CÁO TỔNG HỢP TÀI CHÍNH NĂNG LƯỢNG ---")
                    print(f"Tổng lượng điện tiêu thụ  : {kwh:,.2f} kWh")
                    print(f"Tỷ lệ chiết khấu áp dụng  : {discount:.0f}%")
                    print(f"Tổng tiền phải thanh toán : {total_money:,.2f} VND")
            elif choice == 5:
                print("Đóng ứng dụng. Hẹn gặp lại!")
                logger.info("Đóng ứng dụng thành công.")
                break
            else:
                print("[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!")
                logger.error("[Lỗi]: Người dùng nhập lựa chọn ngoài dải 1-5 ở Menu chính.")
        except ValueError:
            print("[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!")
            logger.error("[Lỗi]: Người dùng nhập ký tự chữ ở Menu chính.")

if __name__ == "__main__":
    main()  
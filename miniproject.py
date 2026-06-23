import logging
from abc import ABC, abstractmethod

logging.basicConfig(
    level=logging.DEBUG,
    format='[%(asctime)s] - [%(levelname)s] - [%(message)s]',
    datefmt='%Y-%m-%d %H:%M:%S'
)

class BaseDevice(ABC):
    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000

    def __init__(self, device_id, name, **kwargs):
        self._id = device_id
        self.name = name
        self.__operating_hours = 0
        super().__init__(**kwargs)

    @property
    def operating_hours(self):
        return self.__operating_hours

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = str(value).strip().upper()

    def add_hours(self, hours):
        self.__operating_hours += hours

    @abstractmethod
    def track_performance(self):
        pass

    @abstractmethod
    def run_diagnostic(self):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseDevice):
            logging.error("Nạp chồng toán tử cộng với đối tượng không hợp lệ.")
            raise TypeError("ERR-IOT-04")
        return self.operating_hours + other.operating_hours

    def __lt__(self, other):
        if not isinstance(other, BaseDevice):
            logging.error("Nạp chồng toán tử so sánh với đối tượng không hợp lệ.")
            raise TypeError("ERR-IOT-04")
        return self.operating_hours < other.operating_hours

    @staticmethod
    def validate_device_code(device_code):
        return len(str(device_code)) == 10 and str(device_code).startswith("IOT")

    @classmethod
    def update_maintenance_cost(cls, new_cost):
        cls.base_maintenance_cost = new_cost


class ProductionRobot(BaseDevice):
    def __init__(self, device_id, name, completed_products=0, **kwargs):
        super().__init__(device_id=device_id, name=name, **kwargs)
        self.completed_products = completed_products

    def track_performance(self):
        logging.debug(f"track_performance: Robot {self._id}")
        if self.operating_hours == 0:
            return 0.0
        return self.completed_products / (self.operating_hours * 50.0)

    def run_diagnostic(self):
        logging.debug(f"run_diagnostic: Robot {self._id}")
        if self.completed_products > 10000:
            return "Cảnh báo cần bảo dưỡng cơ khí"
        return "An Toàn"


class ThermalSensor(BaseDevice):
    def __init__(self, device_id, name, current_temperature=0.0, safety_threshold=80.0, **kwargs):
        super().__init__(device_id=device_id, name=name, **kwargs)
        self.current_temperature = current_temperature
        self.safety_threshold = safety_threshold

    def track_performance(self):
        logging.debug(f"track_performance: Sensor {self._id}")
        return self.current_temperature - self.safety_threshold

    def run_diagnostic(self):
        logging.debug(f"run_diagnostic: Sensor {self._id}")
        if self.current_temperature > self.safety_threshold:
            return "Nguy hiểm: Vượt ngưỡng nhiệt!"
        return "An Toàn"


class HybridSmartActuator(ProductionRobot, ThermalSensor):
    def __init__(self, device_id, name, completed_products=0, current_temperature=0.0, safety_threshold=80.0):
        super().__init__(
            device_id=device_id, 
            name=name, 
            completed_products=completed_products, 
            current_temperature=current_temperature, 
            safety_threshold=safety_threshold
        )

    def track_performance(self):
        logging.debug(f"track_performance: Hybrid {self._id}")
        oee = ProductionRobot.track_performance(self)
        temp_diff = ThermalSensor.track_performance(self)
        return {"OEE": oee, "Temp_Diff": temp_diff}

    def run_diagnostic(self):
        logging.debug(f"run_diagnostic: Hybrid {self._id}")
        robot_diag = ProductionRobot.run_diagnostic(self)
        sensor_diag = ThermalSensor.run_diagnostic(self)
        if "Nguy hiểm" in sensor_diag or "Cảnh báo" in robot_diag:
            return f"Nguy hiểm: Hệ thống cần bảo trì! (Robot: {robot_diag}, Cảm biến: {sensor_diag})"
        return "An Toàn"


class MQTTEngineGateway:
    def process_stream(self, device):
        logging.info(f"Đẩy dữ liệu MQTT cho thiết bị {device._id}")
        print("[Hệ thống MQTT Engine]: Đang khởi tạo băng thông kết nối dữ liệu IoT...")
        print("Xác thực cổng ngoại vi bằng Duck Typing thành công!")
        print(f"Dữ liệu của thiết bị {device._id} đã được đóng gói và xuất chuỗi luồng thành công.")


class ERPReportGateway:
    def process_stream(self, device):
        logging.info(f"Đồng bộ ERP cho thiết bị {device._id}")
        print("[Hệ thống ERP]: Đang khởi tạo luồng đồng bộ...")
        print("Xác thực cổng ngoại vi bằng Duck Typing thành công!")
        print(f"Dữ liệu của thiết bị {device._id} đã được đồng bộ vào hệ thống quản trị.")


def export_telemetry_data(data_gateway, device_object):
    try:
        data_gateway.process_stream(device_object)
    except AttributeError:
        logging.error("Xung đột kiến trúc ngoại vi")
        print("[Lỗi] (ERR-IOT-05): Xung đột kiến trúc! Không thể xuất dữ liệu do cấu hình cổng ngoại vi không tương thích.")


def main():
    devices_list = []
    current_device = None

    while True:
        print("\n=== RIKKEI SMART FACTORY IOT SIMULATOR ===")
        print("1. Đăng ký & Khởi tạo thiết bị IoT mới")
        print("2. Xem thông tin thiết bị & Thứ tự kế thừa (MRO)")
        print("3. Check-in giờ vận hành & Cập nhật chỉ số hiệu suất (Đa hình)")
        print("4. Thực thi quy trình tự chẩn đoán kỹ thuật (Diagnostic)")
        print("5. Cộng gộp thời gian tải & So sánh hao mòn (Operator Overloading)")
        print("6. Xuất dữ liệu vận hành ra Cổng ngoại vi (Duck Typing)")
        print("7. Thoát chương trình")

        try:
            choice = int(input("\nChọn chức năng (1-7): "))
            if choice not in range(1, 8):
                raise ValueError
        except ValueError:
            logging.error("Lỗi nhập Menu chính")
            print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7.")
            continue

        if choice == 1:
            print("\n--- ĐĂNG KÝ THIẾT BỊ IOT MỚI ---")
            print("1. Production Robot (Robot sản xuất lắp ráp)")
            print("2. Thermal Sensor (Cảm biến nhiệt độ)")
            print("3. Hybrid Smart Actuator (Thiết bị truyền động lai)")
            
            try:
                dev_type = int(input("Chọn phân loại thiết bị (1-3): "))
                if dev_type not in [1, 2, 3]:
                    raise ValueError
            except ValueError:
                logging.error("Lỗi chọn phân loại thiết bị")
                print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7.")
                continue

            dev_id = input("Nhập mã thiết bị 10 ký tự: ")
            if not BaseDevice.validate_device_code(dev_id):
                logging.error("Lỗi mã thiết bị không hợp lệ")
                print("[Lỗi] (ERR-IOT-01): Mã thiết bị không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng tiền tố quy định.")
                continue

            dev_name = input("Nhập tên thiết bị: ")
            if not dev_name.strip():
                print("[Lỗi] Tên thiết bị không được để trống.")
                continue

            try:
                if dev_type == 1:
                    new_device = ProductionRobot(device_id=dev_id, name=dev_name)
                    print("[Thành công]: Đăng ký Robot sản xuất thành công!")
                elif dev_type == 2:
                    try:
                        threshold = float(input("Nhập ngưỡng nhiệt độ an toàn biên (độ C): "))
                    except ValueError:
                        print("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.")
                        continue
                    new_device = ThermalSensor(device_id=dev_id, name=dev_name, safety_threshold=threshold)
                    print("[Thành công]: Đăng ký Cảm biến nhiệt thành công!")
                elif dev_type == 3:
                    try:
                        threshold = float(input("Nhập ngưỡng nhiệt độ an toàn biên (độ C): "))
                    except ValueError:
                        print("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.")
                        continue
                    new_device = HybridSmartActuator(device_id=dev_id, name=dev_name, safety_threshold=threshold)
                    print("[Thành công]: Đăng ký Thiết bị truyền động lai thành công!")
                    
                devices_list.append(new_device)
                current_device = new_device
                logging.info(f"Đăng ký thiết bị mới thành công: {current_device._id}")
                print(f"Tên thiết bị: {current_device.name}")
            except TypeError:
                logging.error("Khởi tạo thiết bị trực tiếp từ lớp trừu tượng")
                print("[Lỗi] Hệ thống từ chối khởi tạo lớp trừu tượng.")

        elif choice in [2, 3, 4, 5, 6] and current_device is None:
            logging.warning("Chặn truy cập chức năng khi chưa có thiết bị")
            print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")

        elif choice == 2:
            print("\n--- THÔNG TIN THIẾT BỊ HIỆN TẠI ---")
            print(f"Loại thiết bị: {current_device.__class__.__name__}")
            print(f"Nhà máy: {current_device.factory_name}")
            print(f"Mã thiết bị: {current_device._id}")
            print(f"Tên thiết bị: {current_device.name}")
            print(f"Số giờ vận hành: {current_device.operating_hours} giờ")
            
            if isinstance(current_device, ProductionRobot):
                print(f"Sản phẩm hoàn thành: {current_device.completed_products} sản phẩm")
            if isinstance(current_device, ThermalSensor):
                print(f"Nhiệt độ hiện tại: {current_device.current_temperature} độ C")
                
            mro_path = " -> ".join([cls.__name__ for cls in current_device.__class__.__mro__])
            print(f"[Hệ thống MRO]: {mro_path}")

        elif choice == 3:
            print("\n--- GHI NHẬN SỐ LIỆU VẬN HÀNH ---")
            while True:
                try:
                    hours = float(input("Nhập số giờ chạy mới phát sinh: "))
                    if hours <= 0:
                        raise ValueError
                    break
                except ValueError:
                    logging.error("Nhập sai định dạng số giờ chạy")
                    print("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.")
                    
            current_device.add_hours(hours)

            if isinstance(current_device, ProductionRobot):
                try:
                    new_prods = int(input("Nhập số lượng sản phẩm hoàn thành mới bổ sung: "))
                    if new_prods < 0:
                        raise ValueError
                    current_device.completed_products += new_prods
                except ValueError:
                    print("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.")

            if isinstance(current_device, ThermalSensor):
                try:
                    current_temp = float(input("Nhập nhiệt độ hiện tại mới nhất: "))
                    current_device.current_temperature = current_temp
                except ValueError:
                    print("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.")

            perf_metric = current_device.track_performance()
            print("[Thành công]: Đã cập nhật số liệu vận hành.")
            print(f"Tổng số giờ chạy tích lũy: {current_device.operating_hours} giờ.")
            if isinstance(perf_metric, dict):
                print(f"Chỉ số hiệu suất OEE: {perf_metric['OEE']*100:.1f}% | Biên độ nhiệt: {perf_metric['Temp_Diff']} độ C")
            elif isinstance(current_device, ProductionRobot):
                print(f"Chỉ số hiệu suất thiết bị tổng thể (OEE): {perf_metric*100:.1f}%")
            else:
                print(f"Mức độ chênh lệch nhiệt độ: {perf_metric} độ C")

        elif choice == 4:
            print("\n--- QUY TRÌNH TỰ CHẨN ĐOÁN LỖI KỸ THUẬT ---")
            diag_result = current_device.run_diagnostic()
            if "Nguy hiểm" in diag_result or "Cảnh báo" in diag_result:
                print("[Cảnh báo hệ thống]: Thiết bị phát hiện trạng thái bất thường!")
                print(f"Kết quả chẩn đoán: {diag_result}")
                print(f"Định mức chi phí bảo trì hệ thống dự kiến: {current_device.base_maintenance_cost:,} VND")
            else:
                print("[Thành công]: Thiết bị vận hành ổn định.")
                print(f"Trạng thái: {diag_result}")

        elif choice == 5:
            print("\n--- KIỂM KÊ & SO SÁNH TẢI (OPERATOR OVERLOADING) ---")
            print(f"Thiết bị hiện tại (A): {current_device._id} (Số giờ chạy: {current_device.operating_hours} giờ)")
            
            other_devices = [d for d in devices_list if d != current_device]
            if not other_devices:
                print("[Lỗi] Không có thiết bị đối ứng nào khác trong hệ thống để so sánh.")
                continue

            for idx, d in enumerate(other_devices, 1):
                print(f"{idx}. {d._id} ({d.name} - Số giờ chạy: {d.operating_hours} giờ)")

            target_code = input("Chọn mã thiết bị đối ứng (B) từ danh sách: ")
            target_dev = next((d for d in other_devices if d._id == target_code), None)

            if not target_dev:
                logging.error("Mã đối ứng không tồn tại")
                print("[Lỗi] Hệ thống hủy thao tác do mã thiết bị đối ứng không tồn tại.")
                continue

            try:
                if current_device < target_dev:
                    print("[Kết quả So sánh (__lt__)]: Hao mòn (số giờ chạy) của thiết bị A ÍT HƠN thiết bị B.")
                else:
                    print("[Kết quả So sánh (__lt__)]: Hao mòn (số giờ chạy) của thiết bị A LỚN HƠN HOẶC BẰNG thiết bị B.")
                    
                total_hours = current_device + target_dev
                print(f"[Kết quả Tổng hợp (__add__)]: Tổng thời gian tải vận hành của cả 2 thiết bị là: {total_hours} giờ.")
            except TypeError:
                print("[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.")

        elif choice == 6:
            print("\n--- XUẤT DỮ LIỆU VẬN HÀNH RA CỔNG NGOẠI VI ---")
            print("1. Xuất dữ liệu qua cổng MQTT (Cloud Stream)")
            print("2. Đồng bộ số liệu vào hệ thống quản trị ERP")
            try:
                gateway_choice = int(input("Chọn cổng kết nối ngoại vi (1-2): "))
                if gateway_choice == 1:
                    selected_gateway = MQTTEngineGateway()
                elif gateway_choice == 2:
                    selected_gateway = ERPReportGateway()
                else:
                    raise ValueError
                
                export_telemetry_data(selected_gateway, current_device)
            except ValueError:
                logging.error("Lựa chọn cổng ngoại vi sai")
                print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7.")

        elif choice == 7:
            print("Cảm ơn bạn đã sử dụng hệ thống Quản lý Thiết bị Rikkei Smart Factory IoT Simulator!")
            break

if __name__ == "__main__":
    main()
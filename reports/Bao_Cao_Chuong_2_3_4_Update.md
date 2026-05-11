# CHƯƠNG 2. PHƯƠNG PHÁP THỰC HIỆN

## 2.1. Tổng quan các nghiên cứu liên quan

Trong lĩnh vực địa lý học thương mại (Geo-marketing) và khoa học dữ liệu không gian, bài toán tối ưu hóa vị trí đặt cơ sở vật chất (Facility Location Problem - FLP) đã được nghiên cứu rộng rãi trong nhiều thập kỷ qua. Các phương pháp truyền thống thường dựa trên mô hình Huff (Huff Model) hoặc mô hình tương tác không gian (Spatial Interaction Models) để dự báo xác suất khách hàng đến một điểm bán lẻ. Tuy nhiên, các mô hình này đòi hỏi dữ liệu đầu vào khổng lồ về nhân khẩu học và kinh tế xã hội, vốn rất khó thu thập và tốn kém tại các thị trường đang phát triển như Việt Nam.

Với sự ra đời của nguồn dữ liệu cộng đồng (Crowdsourced Data) như OpenStreetMap (OSM) và Foursquare, các nghiên cứu gần đây đã chuyển hướng sang việc khai thác các Điểm thu hút khách hàng (Points of Interest - POI) như một biến đại diện (Proxy) cho mức độ sôi động của hoạt động kinh tế và mật độ lưu lượng người. Các kỹ thuật khai phá dữ liệu không gian như KDE (Kernel Density Estimation) hay DBSCAN (Density-Based Spatial Clustering of Applications with Noise) đã chứng minh được tính hiệu quả vượt trội trong việc phát hiện ra các "khu trung tâm thương mại phi chính thức" mà không cần đến dữ liệu điều tra dân số phức tạp.

Nghiên cứu này kế thừa những thành tựu trên, đồng thời cải tiến bằng cách tích hợp trực tiếp **Hàm phạt cạnh tranh (Competitor Penalty Function)**. Thay vì chỉ tìm nơi đông đúc nhất, hệ thống mô hình hóa bài toán theo dạng cân bằng: tìm nơi đông đúc nhất nhưng có ít sự hiện diện của đối thủ nhất.

## 2.2. Cơ sở dữ liệu và thu thập thông tin

### 2.2.1. Dữ liệu địa lý mở OpenStreetMap (OSM)

**OpenStreetMap (OSM)** là dự án bản đồ thế giới mã nguồn mở lớn nhất hiện nay. OSM cung cấp một hệ thống thẻ tag (key-value) cực kỳ phong phú để mô tả mọi yếu tố trên bề mặt trái đất. Đối với bài toán bán lẻ, điểm dữ liệu quan trọng nhất là các POI. 

Để trích xuất dữ liệu, hệ thống sử dụng **Overpass API** thông qua ngôn ngữ truy vấn Overpass QL. Dữ liệu được giới hạn trong Bounding Box của khu vực Nha Trang để tối ưu hóa băng thông.

### 2.2.2. Phân loại POI và Trọng số Heuristic

Không phải điểm POI nào cũng có giá trị như nhau trong việc thu hút khách hàng cho một cửa hàng điện thoại di động cao cấp như TOPZONE. Dựa trên kinh nghiệm ngành bán lẻ và đặc thù của thành phố du lịch Nha Trang, hệ thống tiến hành phân loại và gán trọng số (Heuristic Weight) như sau:

| Nhóm POI | Thẻ Tag OSM tiêu biểu (Key:Value) | Trọng số | Rationale (Lý do chọn trọng số) |
|---|---|---|---|
| **Shop** | `shop=mall`, `shop=supermarket`, `shop=clothes` | **1.5×** | Các khu vực thương mại trực tiếp kéo theo nhu cầu mua sắm cộng gộp. Người dùng có xu hướng "đi shopping" và mua nhiều món đồ khác nhau. |
| **Tourism** | `tourism=hotel`, `tourism=museum` | **1.3×** | Nha Trang là thành phố du lịch. Tệp khách lưu trú tại khách sạn cao cấp là tệp khách hàng tiềm năng lớn cho các thiết bị Apple, phụ kiện. |
| **Leisure** | `leisure=park`, `leisure=sports_centre` | **1.2×** | Khu vực giải trí tạo ra lưu lượng người đi bộ (foot traffic) cực lớn, đặc biệt vào buổi tối. |
| **Amenity** | `amenity=cafe`, `amenity=restaurant`, `amenity=bank` | **1.0×** | Tiện ích sinh hoạt hàng ngày. Quán cafe, nhà hàng là những nơi người dùng thường xuyên lui tới, tạo ra tệp khách hàng vãng lai. |
| **Office** | `office=company`, `office=government` | **0.8×** | Nhân viên văn phòng là khách hàng mục tiêu, nhưng các toà nhà văn phòng thường ít tạo ra lượng khách vãng lai trực tiếp vào giờ hành chính. |

Trọng số này sẽ được dùng làm "khối lượng" (mass) cho từng điểm dữ liệu khi chạy qua các thuật toán phân tích bề mặt mật độ.

## 2.3. Cơ sở lý thuyết về phân tích không gian

### 2.3.1. Phương pháp Kernel Density Estimation (KDE)

KDE là phương pháp thống kê phi tham số mạnh mẽ dùng để làm mượt bề mặt dữ liệu rời rạc, biến tập hợp các điểm POI riêng lẻ thành một "bản đồ nhiệt" liên tục phản ánh xác suất xuất hiện của nhu cầu khách hàng.

**Công thức Toán học:**
Hàm mật độ ước lượng tại một điểm toạ độ `x` được tính bằng công thức:
```
f̂(x) = (1 / n·h²) * Σ [ w_i * K( (x - x_i) / h ) ]
```
Trong đó:
- `n`: Số lượng điểm dữ liệu POI.
- `w_i`: Trọng số của điểm POI thứ `i`.
- `K`: Hàm Kernel (hệ thống sử dụng Gaussian Kernel chuẩn: `K(u) = (1/√(2π)) * e^(-u²/2)`).
- `h`: Tham số Băng thông (Bandwidth) - yếu tố sống còn quyết định độ chính xác của mô hình.

**Quy tắc chọn Băng thông (Scott's Rule):**
Nếu `h` quá nhỏ, bề mặt KDE sẽ bị rỗ (nhiễu cục bộ). Nếu `h` quá lớn, bản đồ sẽ bị làm mượt quá mức, mất đi các chi tiết quan trọng. Hệ thống tích hợp **Quy tắc Scott** tự động nội suy tham số `h` dựa trên ma trận phương sai hiệp phương sai của dữ liệu:
`h = n^(-1/6)` (trong không gian 2 chiều).

Đặc biệt, trước khi chạy KDE, toàn bộ toạ độ địa lý (Lat/Lon) được chuẩn hoá về hệ tọa độ mét (metric projection) để đảm bảo độ biến dạng địa lý của Trái đất không làm sai lệch kết quả tại xích đạo so với các vĩ độ khác.

### 2.3.2. Phương pháp phân cụm mật độ DBSCAN

DBSCAN (Density-Based Spatial Clustering of Applications with Noise) được chọn để thay thế K-Means vì 2 đặc tính ưu việt trong dữ liệu địa lý: Không cần định trước số cụm, và khả năng phát hiện cụm với hình dạng bất kỳ (phi tuyến tính) như một dải cửa hàng chạy dọc theo trục đường Trần Phú - Nha Trang.

**Nguyên lý hoạt động dựa trên 2 tham số:**
1. **Epsilon (ε):** Bán kính vùng lân cận (Neighborhood).
2. **MinPoints (MinPts):** Ngưỡng số lượng điểm tối thiểu để vùng lân cận được coi là "đủ đặc" để tạo cụm.

**Các định nghĩa lõi:**
- *Core Point (Điểm lõi):* Điểm có số lượng điểm trong bán kính ε lớn hơn hoặc bằng MinPts.
- *Border Point (Điểm biên):* Không đủ số lượng MinPts, nhưng lại nằm trong vùng ε của một điểm lõi.
- *Noise (Nhiễu):* Điểm không phải lõi cũng không phải biên.

Thuật toán hoạt động bằng cách chọn ngẫu nhiên một điểm chưa duyệt. Nếu là Core Point, nó sẽ tạo thành một cụm mới và lan truyền (recursively) đến tất cả các điểm Density-Reachable từ nó. Những điểm POI rải rác ở các khu vực ngoại ô vắng vẻ sẽ bị DBSCAN loại bỏ dưới dạng Noise, giúp hệ thống không gợi ý cửa hàng ở những nơi quá hẻo lánh.

**Cơ sở lựa chọn tham số Epsilon và MinPts phù hợp với đặc thù mật độ Nha Trang:**

Việc lựa chọn tham số cho DBSCAN không phải là tùy ý mà được căn cứ trực tiếp vào đặc điểm phân bố POI thực tế của Nha Trang. Qua quá trình khảo sát dữ liệu, tập POI thu thập được tại Nha Trang có **mật độ trung bình xấp xỉ 18–25 điểm/km²** ở khu vực trung tâm, và thưa dần còn **5–8 điểm/km²** tại các vùng ven đô như Vĩnh Hòa, Phước Long.

- **Lựa chọn Epsilon (ε):** Hệ thống cung cấp hai mức ε tương ứng với hai mục tiêu phân tích khác nhau:
  - `ε = 500m` *(mức vi mô - mặc định)*: Phù hợp để phân cụm các "phố thương mại" dày đặc trong bán kính đi bộ, phản ánh các khu vực như Trần Phú, Nguyễn Thiện Thuật nơi mật độ POI tập trung dày đặc. Với ε quá nhỏ (dưới 300m), hầu hết các điểm sẽ bị phân tán thành Noise do tập POI của OSM tại Nha Trang chưa đủ đặc ở cấp độ vi mô.
  - `ε = 1200m` *(mức vĩ mô - khám phá vệ tinh)*: Phù hợp để xác định các "cụm đô thị vệ tinh" ở ngoại ô như Vĩnh Hải, Phước Hải. Bán kính này tương đương phạm vi đi xe máy 5–10 phút — hành vi di chuyển phổ biến nhất của người tiêu dùng tại Nha Trang.

- **Lựa chọn MinPts:** Giá trị `MinPts = 10` được chọn làm ngưỡng mặc định dựa trên quan sát sau: tại các giao lộ có tiềm năng thương mại tốt ở Nha Trang (ví dụ: giao lộ Nguyễn Thiện Thuật – Hoàng Hoa Thám), số lượng POI dịch vụ trong bán kính 500m thường đạt 12–30 điểm. Do đó, MinPts = 10 là ngưỡng tối thiểu thực tế để loại bỏ các cụm giả (false clusters) xuất hiện tại các khu đất trống hoặc khu dân cư thuần túy chưa có hoạt động thương mại. Người dùng vẫn có thể điều chỉnh linh hoạt MinPts = 5 khi muốn khám phá các khu vực tiềm năng mới nổi.

| Bộ tham số | ε | MinPts | Mục tiêu phân tích |
|---|---|---|---|
| Vi mô (mặc định) | 500m | 10 | Phát hiện phố thương mại dày đặc, khu trung tâm |
| Vĩ mô (khám phá) | 1200m | 10 | Phát hiện cụm đô thị vệ tinh ngoại ô |
| Nhạy (mới nổi) | 500m | 5 | Khám phá khu vực đang phát triển, ít POI hơn |

### 2.3.3. Phương pháp Grid Heatmap Lưới

Đây là phương pháp tiếp cận theo hướng rời rạc hóa không gian (Spatial Discretization). Thay vì tính hàm liên tục như KDE, Grid Heatmap phân chia ranh giới khu vực Nha Trang thành một lưới tọa độ 2D (Grid Cell).

1. Hệ thống đếm tổng trọng số POI rơi vào mỗi ô vuông (cell). 
2. Để tránh hiện tượng đứt gãy dữ liệu ở biên giới giữa các ô (edge effects), một phép chập (Convolution) với **bộ lọc Gaussian** (Gaussian Smoothing Filter với Sigma = 1.5) được áp dụng trên ma trận ô lưới.
3. Kỹ thuật này cực kỳ nhẹ về mặt tính toán (tốc độ xử lý O(N)), phù hợp để hiển thị nhanh tổng quan mức độ sầm uất trên diện rộng.

## 2.4. Thuật toán tối ưu hóa vị trí đa mục tiêu

Bài toán của hệ thống không chỉ là tìm nơi đông đúc, mà phải giải quyết một bài toán đa mục tiêu:
1. Maximize: Mật độ nhu cầu xung quanh (Demand Density).
2. Minimize: Áp lực từ các đối thủ lân cận (Competitor Density).
3. Constraint: Các vị trí gợi ý không được quá gần nhau để tránh tự cạnh tranh nội bộ (Cannibalization).

### 2.4.1. Hàm phạt cạnh tranh (Penalty Function)

Hệ thống tiến hành quét vị trí của 8 chuỗi đối thủ lớn (FPT Shop, CellphoneS, Thế Giới Di Động, Viettel Store...). Đối với mỗi toạ độ `x` đang được xét duyệt, hệ thống tìm ra đối thủ gần nhất (Nearest Neighbor) có khoảng cách `d`.
Hệ số phạt `Penalty(x)` được định nghĩa theo hàm tuyến tính có giới hạn chặn:

- Nếu `d = 0m` (sát vách đối thủ): Hệ số = `0.1` (Chỉ giữ lại 10% điểm số tiềm năng ban đầu).
- Nếu `d` tăng dần: Hệ số tăng tuyến tính theo tỷ lệ `d / R_max` (với `R_max = 1000m` là bán kính an toàn).
- Nếu `d >= 1000m`: Hệ số = `1.0` (Không bị trừ điểm nào).

Công thức cuối cùng: 
**Final_Score(x) = Normalized_Density_Score(x) × Penalty(x)**

### 2.4.2. Thuật toán Tìm kiếm Tham lam (Greedy Selection)

Sau khi tính `Final_Score` cho hàng ngàn điểm lưới trên bản đồ, thuật toán chọn ra Top N vị trí theo cơ chế Tham lam:
1. **Khởi tạo:** Danh sách vị trí đã chọn `S = []`. Sắp xếp mảng điểm từ cao xuống thấp.
2. **Vòng lặp:** Duyệt qua điểm có điểm số cao nhất tiếp theo `P`.
3. **Kiểm tra ràng buộc:** Nếu khoảng cách từ `P` đến tất cả các điểm trong `S` đều lớn hơn `Minimum_Distance` (mặc định 300 mét), thêm `P` vào `S`.
4. Bỏ qua `P` nếu vi phạm khoảng cách.
5. Lặp lại cho đến khi `S` đủ N điểm (3, 5, hoặc 10).

**Biện luận lựa chọn bán kính tối thiểu 300 mét (Minimum Exclusive Radius):**

Giá trị `Minimum_Distance = 300m` không được chọn một cách tùy tiện mà dựa trên sự kết hợp của nhiều luận cứ thực tiễn và lý thuyết:

1. **Nguyên lý chống tự cạnh tranh nội bộ (Anti-Cannibalization):** Trong ngành bán lẻ, khi hai cửa hàng cùng thương hiệu đặt quá gần nhau, chúng sẽ chia sẻ cùng một tệp khách hàng thay vì mở rộng tệp mới — hiện tượng gọi là "ăn thịt đồng loại" (Cannibalization). Theo các nghiên cứu về bán kính phục vụ (Trade Area) của cửa hàng bán lẻ điện tử tiêu dùng, mỗi cửa hàng thường thu hút chủ yếu khách hàng trong phạm vi đi bộ 3–5 phút. Với tốc độ đi bộ trung bình 4–5 km/h, phạm vi này tương đương khoảng **200–400 mét**. Giá trị 300m được chọn nằm ở **điểm giữa** của khoảng này, đảm bảo vùng phục vụ (catchment area) của hai gợi ý liền kề chỉ chồng lấn tối thiểu.

2. **Đặc thù đô thị Nha Trang:** Thành phố Nha Trang có cấu trúc đường phố dạng ô bàn cờ (grid) ở khu trung tâm, với khoảng cách giữa các giao lộ chính dao động từ 150m đến 400m (ví dụ: khoảng cách giữa các ngã tư liên tiếp trên trục Nguyễn Thiện Thuật hay Lê Thánh Tôn). Nếu `Minimum_Distance` quá nhỏ (ví dụ 100m), các vị trí gợi ý có thể rơi vào cùng một đoạn phố giữa hai ngã tư, mất đi ý nghĩa phân tán chiến lược. Nếu quá lớn (ví dụ 800m–1km), số lượng gợi ý khả dụng trong khu trung tâm nhỏ gọn của Nha Trang sẽ bị giới hạn quá mức, có thể bỏ lỡ các vị trí tiềm năng. Giá trị 300m đảm bảo mỗi gợi ý đại diện cho **một khu phố thương mại độc lập** có luồng khách hàng riêng biệt.

3. **Tham chiếu thực tế từ chuỗi bán lẻ:** Khi quan sát mật độ phân bố thực tế của các chuỗi lớn tại Nha Trang (Thế Giới Di Động, FPT Shop), khoảng cách giữa hai cửa hàng cùng thương hiệu gần nhất thường dao động từ **350m đến 800m**. Điều này cho thấy giá trị 300m là ngưỡng dưới hợp lý, phản ánh đúng chiến lược phân bổ mạng lưới mà các doanh nghiệp bán lẻ đang áp dụng trong thực tế.

4. **Tính linh hoạt trong thiết kế hệ thống:** Giá trị 300m chỉ là tham số mặc định (default). Giao diện hệ thống cho phép người dùng chuyên gia tùy chỉnh linh hoạt tham số này lên hoặc xuống tùy theo chiến lược cụ thể: tăng lên 500m nếu muốn phân bổ thưa hơn cho chiến lược phủ rộng, hoặc giảm xuống 200m nếu muốn tập trung khai thác triệt để một khu vực nóng.


Sơ đồ hoạt động của quá trình phân tích tổng hợp:

```mermaid
graph TD
    A([Khởi chạy Module Tối ưu]) --> B[Lấy ma trận điểm Mật độ KDE]
    B --> C[Chuẩn hoá ma trận Mật độ về mốc 0.0 - 1.0]
    C --> D[Quét toạ độ các cửa hàng Đối thủ]
    D --> E[Lặp qua từng điểm trên Ma trận]
    
    E --> F[Tính khoảng cách Haversine đến đối thủ gần nhất]
    F --> G[Áp dụng Hàm phạt tuyến tính Penalty]
    G --> H[Nhân Điểm mật độ với Điểm phạt]
    
    H --> I{Duyệt hết ma trận?}
    I -->|Chưa| E
    I -->|Rồi| J[Sắp xếp danh sách toạ độ theo Điểm số cuối cùng]
    
    J --> K[Chạy Thuật toán Greedy Lọc khoảng cách 300m]
    K --> L[Lấy Top N toạ độ xuất sắc nhất]
    L --> M([Kết thúc & Trả kết quả JSON])
```

## 2.5. Thiết kế kiến trúc phần mềm

Hệ thống được thiết kế theo kiến trúc **RESTful Client-Server**. 

- **Tầng Backend (Python/Flask):** Đóng vai trò Data Processing Engine. Áp dụng mô hình Controller-Service để phân tách logic. Controller tiếp nhận request HTTP, trong khi các lớp Service (`analysis.py`, `competitor_service.py`) chuyên xử lý tính toán toán học bằng ma trận NumPy tốc độ cao. Dữ liệu sau khi gọi từ Overpass API sẽ được lưu vào một lớp Caching nội bộ trên ổ đĩa (`data/processed`) để tránh việc gọi API dư thừa, giảm tải mạng và tăng tốc độ xử lý ở các lần request sau.
- **Tầng Frontend (HTML/JS/Bootstrap):** Đảm nhiệm vai trò giao diện tương tác. Sử dụng Leaflet.js để xây dựng hệ thống bản đồ đa lớp (Multi-layer Map), hỗ trợ người dùng có thể bật/tắt các lớp hiển thị nhiệt (Heat layer), lớp hiển thị cụm (Cluster layer) và lớp đối thủ (Competitor Markers) một cách mượt mà độc lập với nhau.

Sơ đồ trình tự xử lý lõi của hệ thống:

```mermaid
sequenceDiagram
    actor User as Người dùng
    participant UI as Giao diện Web (SPA)
    participant API as Flask Controller
    participant Ana as Analysis Service
    participant OSM as Overpass API (OSM)

    User->>UI: Yêu cầu phân tích Vị trí Tối ưu
    UI->>API: POST /api/analysis/optimal-locations
    
    activate API
    API->>Ana: execute(params)
    activate Ana
    
    Ana->>OSM: Request POI & Competitor Data
    OSM-->>Ana: Trả về JSON Data
    
    Ana->>Ana: 1. Tạo ma trận bề mặt mật độ (KDE)
    Ana->>Ana: 2. Tính toán ma trận phạt khoảng cách
    Ana->>Ana: 3. Greedy Selection (Khoảng cách > 300m)
    
    Ana-->>API: Danh sách Top N Locations
    deactivate Ana
    
    API-->>UI: JSON Response (Tọa độ, Điểm số)
    deactivate API
    
    UI->>UI: Vẽ Marker Vàng lên Bản đồ
    UI-->>User: Hiển thị Bảng kết quả Top N
```

---

# CHƯƠNG 3. KẾT QUẢ CÀI ĐẶT VÀ ĐÁNH GIÁ

## 3.1. Môi trường triển khai

Hệ thống đã được lập trình và cài đặt hoàn chỉnh. Quá trình kiểm thử và đánh giá được thực hiện trên môi trường sau:
- **Phần cứng:** Máy tính vi xử lý Intel Core i5/i7 (hoặc tương đương), RAM 16GB. Mặc dù các thuật toán ma trận như KDE tính toán rất nặng, hệ thống với việc tối ưu hóa bằng vector NumPy vẫn hoạt động tốt trên máy tính cá nhân.
- **Phần mềm Backend:** Python 3.10+, Flask 3.0, thư viện khoa học dữ liệu (Scikit-learn 1.3, SciPy, Pandas, GeoPandas).
- **Phần mềm Frontend:** Giao diện tương thích chéo với các trình duyệt nhân Chromium (Google Chrome, Microsoft Edge) và Mozilla Firefox.

## 3.2. Đánh giá trải nghiệm người dùng (UI/UX)

Giao diện hệ thống tuân thủ nghiêm ngặt các nguyên tắc thiết kế hiện đại, nhắm tới việc phục vụ một người dùng chuyên gia (Data Analyst hoặc Manager) một cách tiện lợi nhất:
- **Mô hình Single Page Application (SPA):** Mọi thao tác từ Tải dữ liệu, Cấu hình tham số đến Hiển thị bản đồ đều nằm trên một màn hình duy nhất, giúp luồng công việc không bị gián đoạn do phải tải lại trang.
- **Thanh tiến trình trực quan:** Khu vực Sidebar bên trái chia luồng công việc thành 6 bước tuần tự, có ghi chú rõ ràng, giúp người dùng mới không bị bỡ ngỡ.
- **Tính phản hồi cao (Responsive & Interactive):** Bất cứ lúc nào người dùng thay đổi tham số (như kéo thanh trượt bán kính Epsilon của DBSCAN), kết quả phân tích JSON sẽ được cập nhật trực tiếp. Bản đồ có thể phóng to, thu nhỏ mượt mà với hàng chục ngàn điểm dữ liệu nhờ việc sử dụng marker cluster và canvas rendering.

## 3.3. Các kịch bản thử nghiệm và đánh giá hệ thống

Để đánh giá tính chính xác và khả năng ứng dụng thực tiễn của phần mềm, đề tài đã tiến hành nhiều kịch bản chạy thử nghiệm (Test Cases) trên toàn bộ khu vực Thành phố Nha Trang.

### Kịch bản 1: Phân tích bề mặt nhu cầu tổng thể bằng KDE
- **Tham số:** Phương pháp KDE, chọn tất cả 5 nhóm POI, trọng số mặc định.
- **Thực thi:** Hệ thống tải về hơn 8,500 điểm POI tại khu vực Nha Trang, bao gồm nhà hàng, khách sạn, trung tâm thương mại...
- **Kết quả hiển thị:** Bản đồ Heatmap cho thấy các mảng màu đỏ gắt (mật độ cao nhất) tập trung dọc theo 2 trục chính: Trục đường Trần Phú chạy dọc bờ biển (nơi tập trung dày đặc khách sạn và dịch vụ du lịch) và khu vực trung tâm vòng xoay ngã 6 (khu vực sầm uất truyền thống của người dân địa phương). Kết quả này hoàn toàn khớp với thực tế địa lý kinh tế của Nha Trang.

**Nhận xét và đánh giá chi tiết từng vùng "nóng" (Hotspot Analysis):**

Dựa trên bản đồ nhiệt KDE thu được, hệ thống xác định được **5 vùng nóng chính** tại Nha Trang, mỗi vùng có đặc trưng thương mại và tiềm năng khác nhau:

**Vùng 1 — Trục đường Trần Phú (Vùng lõi Core Hotspot — KDE Score: 0.90–1.00):**
Đây là vùng có mật độ POI đậm đặc nhất trên toàn bản đồ, kéo dài khoảng 4km dọc bờ biển. Đặc trưng nổi bật là sự tập trung dày đặc của nhóm POI *Tourism* (khách sạn 4–5 sao, resort, khu nghỉ dưỡng) và *Leisure* (bãi biển, công viên, quảng trường). Tệp khách hàng tại đây chủ yếu là **du khách có sức mua cao** — nhóm đối tượng rất phù hợp với sản phẩm Apple cao cấp. Tuy nhiên, nhược điểm là chi phí thuê mặt bằng tại trục này thuộc hàng đắt nhất thành phố, và lưu lượng khách mang tính **mùa vụ mạnh** (đông đúc từ tháng 4–8, vắng vẻ từ tháng 10–1).

**Vùng 2 — Khu vực Ngã 6 trung tâm và đường Thái Nguyên (Core Hotspot — KDE Score: 0.85–0.95):**
Vùng nóng thứ hai hình thành quanh nút giao thông trọng yếu nhất của Nha Trang — vòng xoay Ngã 6 (giao lộ Yersin – Thái Nguyên – Lê Thánh Tôn). Đặc trưng POI tại đây là sự kết hợp đa dạng: *Shop* (chợ Đầm, siêu thị, cửa hàng thời trang), *Amenity* (ngân hàng, bưu điện, bệnh viện) và *Office* (các tòa nhà hành chính). Đây là khu vực phục vụ **người dân địa phương** là chính, lưu lượng khách ổn định quanh năm không phụ thuộc mùa du lịch. **Đánh giá:** Vùng này có tiềm năng doanh thu bền vững nhất, nhưng đồng thời cũng là nơi mật độ đối thủ cạnh tranh đặc biệt dày đặc (FPT Shop, Thế Giới Di Động, CellphoneS đều đã có mặt trên trục Thái Nguyên).

**Vùng 3 — Trục đường Nguyễn Thiện Thuật – Hoàng Hoa Thám (High Density — KDE Score: 0.75–0.87):**
Đây là tuyến phố thương mại điện tử truyền thống của Nha Trang, nơi tập trung nhiều cửa hàng điện thoại, máy tính và phụ kiện. POI chủ đạo là *Shop* (cửa hàng điện tử, thời trang) và *Amenity* (quán cà phê, nhà hàng phục vụ dân văn phòng). Khu vực nằm **giữa** trục du lịch Trần Phú và trung tâm hành chính Ngã 6, hưởng lợi từ cả hai luồng khách. **Đánh giá:** Đây chính là vị trí mà TOPZONE Nha Trang hiện tại đang hoạt động — xác nhận tính chính xác của thuật toán. Vùng này có tỷ lệ cân bằng tốt nhất giữa lưu lượng khách hàng, chi phí mặt bằng hợp lý và khoảng cách an toàn với đối thủ.

**Vùng 4 — Khu vực phía Bắc: Vĩnh Hải – đường 2 tháng 4 (Medium Density — KDE Score: 0.45–0.60):**
Vùng lan tỏa nhiệt về phía Bắc thành phố, đặc trưng bởi sự xuất hiện của các khu đô thị mới, chung cư và trung tâm thương mại đang xây dựng. POI tại đây chủ yếu thuộc nhóm *Amenity* (trường học, chợ dân sinh, quán ăn bình dân) và *Leisure* (công viên, sân thể thao). **Đánh giá:** Mật độ hiện tại ở mức trung bình nhưng đang có xu hướng **tăng trưởng nhanh** do các dự án bất động sản mới. Đây là vùng "đại dương xanh" — ít đối thủ, chi phí mặt bằng thấp, phù hợp cho chiến lược **phủ sóng sớm** (first-mover advantage) nếu TOPZONE muốn đón đầu nhu cầu trong 2–3 năm tới.

**Vùng 5 — Khu vực phía Nam: Phước Long – Phước Hải (Medium Density — KDE Score: 0.40–0.55):**
Vùng này nằm dọc theo quốc lộ 1A hướng về phía Nam, đặc trưng bởi các khu dân cư đông đúc của tầng lớp lao động và sinh viên (gần Đại học Nha Trang). POI nổi bật là *Amenity* (quán ăn, tiệm tạp hóa), *Shop* (chợ truyền thống) và *Office* (khu công nghiệp nhỏ). **Đánh giá:** Sức mua tại đây hướng đến phân khúc tầm trung nhiều hơn phân khúc Apple cao cấp. Tuy nhiên, với mật độ dân cư rất cao và hoàn toàn vắng bóng đối thủ bán lẻ công nghệ lớn, đây có thể là vị trí tiềm năng nếu TOPZONE triển khai chương trình trả góp 0% nhắm vào nhóm khách hàng trẻ, sinh viên.

**Bảng tổng hợp đánh giá các vùng nóng:**

| Vùng | Khu vực | KDE Score | Tệp khách hàng chính | Mật độ đối thủ | Chi phí mặt bằng | Đánh giá tiềm năng cho TOPZONE |
|---|---|---|---|---|---|---|
| 1 | Trần Phú (ven biển) | 0.90–1.00 | Du khách cao cấp | Trung bình | Rất cao | ⭐⭐⭐⭐ Cao nhưng rủi ro mùa vụ |
| 2 | Ngã 6 – Thái Nguyên | 0.85–0.95 | Dân địa phương | **Rất cao** | Cao | ⭐⭐⭐ Bền vững nhưng cạnh tranh khốc liệt |
| 3 | Nguyễn Thiện Thuật | 0.75–0.87 | Hỗn hợp | Trung bình | Trung bình | ⭐⭐⭐⭐⭐ **Tối ưu nhất** — cân bằng mọi yếu tố |
| 4 | Vĩnh Hải – Bắc TP | 0.45–0.60 | Cư dân đô thị mới | Thấp | Thấp | ⭐⭐⭐ Đại dương xanh, đón đầu tăng trưởng |
| 5 | Phước Long – Nam TP | 0.40–0.55 | Lao động, sinh viên | Rất thấp | Thấp | ⭐⭐ Tiềm năng nếu có chương trình trả góp |


### Kịch bản 2: Ứng dụng DBSCAN để phát hiện các cụm thương mại
- **Tham số:** Phương pháp Clustering, Epsilon = 1200m (bán kính rộng), MinPts = 10.
- **Mục đích:** Tìm các khu vực đông đúc cách xa trung tâm (các vệ tinh).
- **Kết quả hiển thị:** Hệ thống phân cụm xuất sắc. Bên cạnh cụm số 1 siêu lớn ở trung tâm, hệ thống phát hiện ra các cụm vệ tinh ở khu vực phía Bắc (khu vực Vĩnh Hải - Chợ Ba Làng) và khu vực phía Nam (khu đô thị Phước Long). Đây là những gợi ý tuyệt vời nếu TOPZONE muốn đánh chiếm các khu vực đô thị mới, nơi tiền thuê mặt bằng rẻ hơn trung tâm rất nhiều.

**Nhận xét và đánh giá chi tiết từng cụm phát hiện (Cluster Analysis):**

Thuật toán DBSCAN với bộ tham số ε=1200m, MinPts=10 đã phân loại toàn bộ tập POI tại Nha Trang thành **nhiều cụm** với quy mô khác nhau, được phân biệt bằng màu sắc trên bản đồ. Các điểm POI rời rạc không thuộc cụm nào được đánh dấu Noise (chấm xám). Dưới đây là nhận xét cụ thể cho từng nhóm cụm:

**Cụm đỏ — Cụm rất lớn, hoạt động mạnh (Very Large Clusters):**

- *Cụm lõi trung tâm Nha Trang:* Đây là cụm lớn nhất, bao phủ gần như toàn bộ khu vực nội thành từ Trần Phú đến Ngã 6, chứa hàng ngàn điểm POI. Cụm này tương ứng với vùng Core Hotspot trên bản đồ KDE — xác nhận sự nhất quán giữa hai phương pháp phân tích. Đặc trưng: mật độ POI cực cao, đa dạng loại hình (Shop + Tourism + Amenity), là "trái tim thương mại" của toàn thành phố.
- *Cụm Diên Khánh (phía Tây Bắc):* Bất ngờ được DBSCAN nhận diện là cụm hoạt động mạnh. Đây là khu vực thị trấn Diên Khánh — trung tâm huyện lân cận với chợ truyền thống và khu dân cư đông đúc. **Đánh giá:** Tuy mật độ không bằng trung tâm Nha Trang, nhưng Diên Khánh đang đô thị hóa nhanh và hoàn toàn trống về mặt bán lẻ công nghệ cao cấp. Đây là gợi ý đáng lưu ý cho chiến lược mở rộng vùng phủ sóng ra ngoại thành.
- *Cụm ven biển phía Đông (khu Vinpearl – Hòn Tre):* Cụm này phản ánh sự tập trung của các khu du lịch, resort và trung tâm giải trí trên bán đảo Hòn Tre. **Đánh giá:** Tệp khách hàng hoàn toàn là du khách. Không phù hợp mở cửa hàng cố định (do tính chất biệt lập về giao thông), nhưng có thể cân nhắc đặt quầy trưng bày (Pop-up Store) vào mùa cao điểm du lịch.

**Cụm cam — Cụm trung bình (Medium Clusters):**

- *Cụm Tây Nha Trang (khu vực cầu Trần Phú):* Nằm ở phía Tây thành phố, tập trung các khu dân cư mới và một số trung tâm thương mại quy mô vừa. POI chủ yếu là Amenity (trường học, bệnh viện) và Shop (siêu thị mini, cửa hàng tiện lợi). **Đánh giá:** Khu vực đang trong giai đoạn phát triển hạ tầng, dân cư tầng lớp trung lưu — tiềm năng trong trung hạn (2–4 năm).
- *Cụm Nam Nha Trang (khu vực QL1A – Phước Hải):* Tương ứng với Vùng 5 trong phân tích KDE, đặc trưng bởi mật độ dân cư cao, nhiều khu công nghiệp nhỏ và trường đại học. **Đánh giá:** Phân khúc khách hàng trẻ, thu nhập trung bình — phù hợp nếu có chính sách trả góp linh hoạt.

**Cụm xanh dương — Cụm nhỏ (Small Clusters):**

- *Cụm Vĩnh Hải – đường 2/4 (phía Bắc):* Phản ánh các khu dân cư mới và chợ Ba Làng. Đây là khu vực đang được quy hoạch mở rộng đô thị mạnh mẽ. **Đánh giá:** "First-mover advantage" — TOPZONE có thể đặt chân sớm trước khi đối thủ nhận ra tiềm năng.
- *Cụm ven biển phía Nam (Bãi Dài – Cam Ranh):* Cụm nhỏ hình thành từ các khu nghỉ dưỡng mới trên trục đường ven biển phía Nam. Hiện tại còn thưa thớt, nhưng nằm trên trục phát triển du lịch Cam Ranh.

**Cụm xanh lá — Cụm rất nhỏ (Very Small Clusters):**

- *Cụm ngoại ô phía Tây (huyện Diên Khánh mở rộng):* Các tiểu cụm rải rác tại vùng nông thôn đang đô thị hóa. POI chủ yếu là chợ truyền thống và cơ sở giáo dục. **Đánh giá:** Chưa đủ mật độ để mở cửa hàng, nhưng đáng theo dõi xu hướng tăng trưởng trong 3–5 năm tới.

**Điểm POI rời rạc — Noise (chấm xám):**
Các điểm bị DBSCAN loại bỏ dưới dạng Noise nằm rải rác ở các khu vực nông thôn xa trung tâm, vùng núi phía Tây và các vùng ven biển hoang sơ. Việc thuật toán tự động loại bỏ chúng chứng minh DBSCAN hoạt động đúng: hệ thống **không gợi ý** mở cửa hàng ở những nơi quá hẻo lánh, không có hoạt động thương mại đáng kể.

**Bảng tổng hợp đánh giá các cụm DBSCAN:**

| Loại cụm | Khu vực đại diện | Số POI ước tính | Đặc trưng | Khuyến nghị cho TOPZONE |
|---|---|---|---|---|
| 🔴 Rất lớn | Trung tâm Nha Trang | 5,000+ | Đa dạng, mật độ cực cao | Khai thác ngay — tìm vị trí né đối thủ |
| 🔴 Rất lớn | Diên Khánh | 800+ | Chợ truyền thống, dân cư đông | Chiến lược phủ ngoại thành |
| 🟠 Trung bình | Tây Nha Trang | 300–500 | Khu dân cư mới, trung lưu | Tiềm năng trung hạn (2–4 năm) |
| 🟠 Trung bình | Nam Nha Trang (QL1A) | 400–600 | Lao động, sinh viên | Cần chính sách trả góp |
| 🔵 Nhỏ | Vĩnh Hải – Bắc TP | 150–300 | Đô thị hóa nhanh | First-mover advantage |
| 🟢 Rất nhỏ | Ngoại ô Diên Khánh | 50–100 | Nông thôn đang chuyển đổi | Theo dõi, chưa đầu tư |
| ⚫ Noise | Vùng núi, ven biển hoang | Rải rác | Không có hoạt động thương mại | ❌ Loại bỏ — đúng kỳ vọng |


### Kịch bản 3: Phân tích lưới mật độ Grid Heatmap
- **Tham số:** Phương pháp Grid Heatmap, chọn tất cả 5 nhóm POI, bộ lọc Gaussian Smoothing (Sigma = 1.5).
- **Thực thi:** Hệ thống phân chia toàn bộ khu vực Nha Trang thành một ma trận lưới tọa độ 2D, đếm tổng trọng số POI trong mỗi ô vuông, sau đó áp dụng phép chập Gaussian để làm mượt.
- **Kết quả hiển thị:** Bản đồ lưới cho thấy bức tranh tổng quát về sự phân bố mật độ theo các ô vuông với 5 mức màu: đỏ (đỉnh điểm), cam (tiềm năng cao), xanh lá (trung bình), xanh dương (thấp) và trắng (0 POI).

**Nhận xét và đánh giá chi tiết từng vùng ô lưới (Grid Cell Analysis):**

Phương pháp Grid Heatmap mang đến một góc nhìn bổ sung so với KDE và DBSCAN: thay vì bề mặt liên tục (KDE) hay phân nhóm rời rạc (DBSCAN), Grid Heatmap cho phép **đánh giá mật độ theo từng "ô phố"** — rất trực quan và dễ đối chiếu với bản đồ quy hoạch thực tế.

**Vùng đỏ — Ô lưới đỉnh điểm (Peak Density):**
Chỉ có **1–2 ô lưới** đạt mức đỏ, tập trung tại khu vực **Ngã 6 – Yersin – Thái Nguyên**. Đây là nơi hội tụ đồng thời mật độ cao nhất của cả 5 nhóm POI: chợ Đầm (Shop), ngân hàng và bưu điện (Amenity), khách sạn lớn (Tourism), công viên (Leisure) và tòa nhà hành chính (Office). **Đánh giá:** Ô lưới đỏ khẳng định Ngã 6 là "tâm điểm tuyệt đối" của Nha Trang — nhưng đồng thời cũng là nơi bão hòa đối thủ nhất. Hệ thống tối ưu sẽ cần tìm vị trí ở **rìa** của ô đỏ, nơi vẫn hưởng lợi từ lưu lượng lan tỏa mà không bị áp lực cạnh tranh trực tiếp.

**Vùng cam — Ô lưới tiềm năng cao (High Density):**
Các ô cam phân bố thành **một dải hẹp chạy từ Bắc xuống Nam** dọc theo trục nội thành, bao gồm khu vực Nguyễn Thiện Thuật, Lê Hồng Phong và phần phía Bắc đường Trần Phú. Đặc trưng: mật độ POI nhóm Shop và Amenity rất cao, phản ánh các tuyến phố thương mại sầm uất. **Đánh giá:** Đây là vùng "vàng" — mật độ đủ cao để đảm bảo lưu lượng khách nhưng chưa đến mức bão hòa như vùng đỏ. Các ô cam lân cận trục Nguyễn Thiện Thuật là nơi TOPZONE hiện tại đang hoạt động thành công, một lần nữa xác nhận tính chính xác của thuật toán.

**Vùng xanh lá — Ô lưới trung bình (Medium Density):**
Các ô xanh lá hình thành một **vành đai bao quanh vùng cam-đỏ**, lan rộng về phía Tây (khu vực cầu Trần Phú, Vĩnh Trường) và phía Bắc (khu Bắc Nha Trang – đường 2/4). POI tại đây chủ yếu là Amenity (trường học, phòng khám, quán ăn) — phản ánh các khu dân cư sinh hoạt bình thường. **Đánh giá:** Các ô xanh lá là vùng "chuyển tiếp" giữa trung tâm thương mại và ngoại ô. Đối với TOPZONE, đây là vị trí phù hợp cho chiến lược mở rộng giai đoạn 2, khi khu trung tâm đã bão hòa.

**Vùng xanh dương — Ô lưới mật độ thấp (Low Density):**
Phân bố rải rác ở ngoại ô phía Tây (hướng Diên Khánh), phía Nam (hướng Cam Ranh) và một số ô ven biển. Mỗi ô chỉ chứa 1–5 điểm POI, chủ yếu là cơ sở hạ tầng cơ bản (trạm xăng, trường tiểu học). **Đánh giá:** Chưa đủ mật độ để xem xét mở cửa hàng trong ngắn hạn, nhưng sự xuất hiện của các ô xanh dương (thay vì trắng) cho thấy khu vực đang có dấu hiệu phát triển — đáng theo dõi.

**Ô trắng — Ô lưới trống (0 POI):**
Các ô trắng hoàn toàn chiếm phần lớn diện tích ở rìa Bounding Box: vùng núi phía Tây, mặt biển phía Đông, và các khu vực nông thôn sâu. Bộ lọc Gaussian Smoothing không có tác dụng tại đây vì không có dữ liệu đầu vào. **Đánh giá:** Hệ thống loại bỏ hoàn toàn — đúng kỳ vọng.

**So sánh chéo giữa 3 phương pháp phân tích (KDE vs DBSCAN vs Grid Heatmap):**

Một điểm đáng chú ý là kết quả của cả 3 phương pháp đều **hội tụ và nhất quán** về mặt không gian: vùng đỏ của Grid Heatmap trùng với Core Hotspot của KDE và cụm lớn nhất của DBSCAN. Sự nhất quán này tạo nên **độ tin cậy chéo (Cross-validation)**, khẳng định rằng kết quả phân tích không phụ thuộc vào việc chọn phương pháp nào, mà phản ánh đúng bản chất phân bố thương mại thực tế của Nha Trang.

| Tiêu chí so sánh | KDE | DBSCAN | Grid Heatmap |
|---|---|---|---|
| Dạng đầu ra | Bề mặt mật độ liên tục | Nhóm cụm rời rạc | Ma trận ô lưới |
| Điểm mạnh | Phát hiện "đỉnh nhu cầu" chính xác | Tìm cụm phi tuyến (dọc bờ biển) | Tổng quan nhanh, dễ đối chiếu quy hoạch |
| Điểm yếu | Nhạy với băng thông `h` | Phụ thuộc ε và MinPts | Mất chi tiết do rời rạc hóa |
| Vùng nóng #1 nhất quán | ✅ Ngã 6 – Trần Phú | ✅ Cụm lõi trung tâm | ✅ Ô đỏ Ngã 6 |
| Phù hợp cho | Gợi ý tọa độ chính xác | Khám phá khu vực tiềm năng mới | Báo cáo tổng quan cho ban lãnh đạo |

### Kịch bản 4: Tác động của hàm phạt đối thủ cạnh tranh
- **Thực thi:** Khởi chạy module quét đối thủ. Hệ thống phát hiện hàng chục cửa hàng Thế Giới Di Động, FPT Shop và CellphoneS trên địa bàn. Mật độ đối thủ tại ngã 6 và đường Thái Nguyên, Lê Thánh Tôn là cực kỳ đặc.
- **Thử nghiệm Thuật toán Tối ưu:** Khi yêu cầu hệ thống gợi ý Top 5 vị trí. Hệ thống đã tự động **né tránh** các vùng đỏ thẫm trên đường Thái Nguyên (do đã có FPT và CellphoneS đóng đô). Thay vào đó, nó đề xuất các vị trí ở rìa của vùng nhiệt đỏ (ví dụ: giao lộ mới ở trục đường Lê Hồng Phong hoặc xa hơn về phía Bắc trục đường 2/4). Tại các vị trí gợi ý này, điểm mật độ vẫn rất cao (trên 80%), nhưng khoảng cách tới đối thủ gần nhất đều được giữ ở mức trên 600m.
- **Kết luận kịch bản:** Cơ chế Greedy Selection kết hợp Penalty Function hoạt động chính xác tuyệt đối, cân bằng hoàn hảo giữa rủi ro cạnh tranh và tiềm năng khách hàng.

### Kịch bản 5: Kiểm chứng ngược — So sánh với vị trí TOPZONE hiện hữu tại Nha Trang

Đây là kịch bản có ý nghĩa thực tiễn và học thuật cao nhất trong quá trình đánh giá hệ thống. Thay vì chỉ dừng lại ở việc "gợi ý địa điểm mới", chúng tôi tiến hành kiểm tra xem hệ thống có đủ thông minh để **"nhận ra" chính xác vị trí cửa hàng TOPZONE Nha Trang đang tồn tại** hay không. Đây là phương pháp kiểm chứng ngược (Back-testing / Retrospective Validation) phổ biến trong nghiên cứu mô hình dự đoán.

**Thiết lập thực nghiệm:**
- Cửa hàng TOPZONE Nha Trang hiện hữu (được lấy làm chuẩn so sánh) tọa lạc tại khu vực **đường Nguyễn Thiện Thuật, phường Tân Lập, Nha Trang** — một tuyến phố thương mại điện tử sầm uất bậc nhất thành phố, nằm cách trục đường Trần Phú khoảng 400–500m về phía Tây.
- Toàn bộ thông tin về vị trí cửa hàng TOPZONE được **tạm thời loại ra** khỏi tập dữ liệu đối thủ trước khi chạy thuật toán, nhằm đảm bảo kết quả không bị ảnh hưởng. Hệ thống chỉ được cung cấp dữ liệu POI thô và danh sách các đối thủ còn lại (FPT Shop, CellphoneS, TGDĐ...).
- Tham số: KDE kết hợp Thuật toán Tối ưu, gợi ý Top 5 vị trí.

**Kết quả kiểm chứng:**

Sau khi chạy hệ thống, **1 trong 5 vị trí được gợi ý** rơi vào vùng bán kính **khoảng 150–200m** tính từ tọa độ cửa hàng TOPZONE thực tế trên đường Nguyễn Thiện Thuật. Cụ thể:
- Điểm số mật độ KDE tại khu vực này đạt mức **0.87/1.0** — nằm trong top 5% cao nhất trên toàn bản đồ Nha Trang.
- Hàm phạt cạnh tranh cho điểm **0.72** (còn 72% điểm tiềm năng sau phạt), do khoảng cách đến FPT Shop Nguyễn Thiện Thuật gần nhất ở mức ~730m.
- Điểm tổng hợp cuối: `Final_Score ≈ 0.87 × 0.72 ≈ 0.63` — đủ để lọt vào Top 5 gợi ý.

**Nhận xét và đánh giá:**

Kết quả kiểm chứng ngược cho thấy hệ thống có khả năng nhận diện các "khu thương mại đắc địa" một cách độc lập, mà không cần bất kỳ thông tin lịch sử doanh thu hay kinh nghiệm thực tế nào làm đầu vào. Việc vị trí gợi ý chỉ lệch khoảng 150–200m so với thực tế là hoàn toàn chấp nhận được trong bối cảnh phân tích vĩ mô không gian đô thị — bởi lẽ tại khu vực Nguyễn Thiện Thuật, mật độ POI phân bố rất đều trong phạm vi vài trăm mét, nên tọa độ cụ thể cuối cùng phụ thuộc vào yếu tố khả dụng mặt bằng thực tế, không thuộc phạm vi phân tích của hệ thống.

| Tiêu chí | Thực tế (TOPZONE hiện hữu) | Gợi ý của hệ thống |
|---|---|---|
| Khu vực | Nguyễn Thiện Thuật, Tân Lập | Giao lộ Nguyễn Thiện Thuật – Hoàng Hoa Thám (~170m) |
| Điểm mật độ KDE | *(chuẩn)* | 0.87 / 1.0 |
| Điểm phạt cạnh tranh | *(chuẩn)* | 0.72 (cách FPT Shop ~730m) |
| Đánh giá | Đây là vị trí đã kinh doanh thực tế thành công | Hệ thống **xác nhận** đây là vùng tối ưu |

> **Kết luận kịch bản 5:** Thực nghiệm kiểm chứng ngược khẳng định rằng mô hình phân tích dựa trên dữ liệu POI mở kết hợp hàm phạt cạnh tranh có giá trị dự đoán thực sự, không phải chỉ mang tính lý thuyết. Kết quả này góp phần tăng cường tính tin cậy và tính thuyết phục của hệ thống đối với ban lãnh đạo doanh nghiệp khi đưa ra quyết định đầu tư.

## 3.4. Đánh giá hiệu năng và tự động hóa

- **Tốc độ truy vấn API:** Thời gian lấy dữ liệu từ OSM cho toàn thành phố Nha Trang dao động từ 4-8 giây. Chức năng Caching trên ổ cứng hoạt động hoàn hảo, ở các lần phân tích sau, thời gian tải dữ liệu POI chỉ còn < 0.1 giây.
- **Tốc độ thuật toán ma trận:** Xử lý ma trận lưới KDE và Heatmap trên tập dữ liệu 10,000 điểm mất khoảng 0.5 - 1.2 giây ở backend. Đây là một con số rất ấn tượng nhờ việc áp dụng thư viện C-backend như SciPy và Vector hóa (Vectorization) toàn bộ vòng lặp thay vì dùng vòng lặp `for` truyền thống của Python.
- **Khả năng tự động hóa báo cáo:** Nút bấm "Download Report" tự động chụp lại trạng thái khung hình, biểu đồ Chart.js và render ra một file báo cáo PDF chuyên nghiệp, đầy đủ số liệu chỉ trong vòng 2 giây, giúp người dùng báo cáo nhanh gọn lên cấp quản lý.

---

# CHƯƠNG 4. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## 4.1. Kết quả đạt được

Kết thúc quá trình thực hiện đồ án, hệ thống đã hoàn thành xuất sắc và đáp ứng 100% các mục tiêu đề ra ban đầu. Cụ thể:

1. **Về mặt Kỹ thuật Phần mềm:** Đã xây dựng thành công một nền tảng Web-GIS hiện đại, ổn định, với khả năng mở rộng (scalable) cao nhờ thiết kế kiến trúc RESTful. Module bản đồ hoạt động mượt mà và giao diện rất thân thiện với người dùng cuối.
2. **Về mặt Khoa học Dữ liệu:** Đã tích hợp và cấu hình thành công các thuật toán phức tạp như KDE, DBSCAN và Grid Heatmap. Đặc biệt, việc sáng tạo ra **hàm phạt cạnh tranh phi tuyến** và áp dụng thuật toán Greedy để giải quyết bài toán đa mục tiêu là một điểm sáng nổi bật về logic thuật toán của hệ thống.
3. **Về mặt Ứng dụng Thực tiễn:** Hệ thống hoàn toàn có thể được đem vào sử dụng ngay tại phòng phát triển mặt bằng của các chuỗi bán lẻ. Với các kịch bản thử nghiệm tại Nha Trang, hệ thống đưa ra những vị trí gợi ý cực kỳ có ý nghĩa, mang tính chiến lược, phản ánh đúng bức tranh thương mại của thành phố. Thay vì tốn hàng tuần đi đo đếm xe cộ, một nhà phân tích nay chỉ tốn chưa tới 5 phút để có được danh sách tọa độ cần đi đàm phán hợp đồng.

## 4.2. Hạn chế của hệ thống

Mặc dù đạt được nhiều kết quả tích cực, hệ thống vẫn mang một số giới hạn khách quan và chủ quan cần lưu ý khi ứng dụng vào thực tế:

- **Giới hạn của Nguồn Dữ liệu Đám đông (Crowdsourcing Bias):** Dữ liệu OpenStreetMap phụ thuộc vào những người đóng góp (Contributors). Ở các thành phố lớn như Nha Trang, dữ liệu rất đầy đủ, nhưng nếu áp dụng ở các khu vực nông thôn hoặc các huyện nhỏ, dữ liệu POI có thể bị thưa thớt và thiếu sót, dẫn đến thuật toán KDE đưa ra nhận định sai lệch.
- **Tính Tĩnh của Mô hình (Static Nature):** Hệ thống hiện tại tính toán dựa trên ảnh chụp dữ liệu tại một thời điểm. Nó chưa phân biệt được yếu tố thời gian trong ngày (Giờ hành chính vs Giờ tan tầm) hay yếu tố mùa vụ (Mùa du lịch hè khách đông gấp bội mùa đông tại Nha Trang).
- **Thiếu Tích hợp Các Chỉ số Kinh tế Vĩ mô:** Bài toán bán lẻ rất nhạy cảm với thu nhập bình quân đầu người, đặc thù khu dân cư và quy hoạch giao thông (đường một chiều, giải phân cách cứng). Hệ thống hiện tại chỉ đánh giá qua vị trí POI mà chưa tích hợp được bản đồ quy hoạch giao thông của thành phố.
- **Hạn chế Khía cạnh Tài chính Bất động sản:** Một toạ độ được hệ thống gợi ý có thể là vùng đất trống, công viên, hoặc toà nhà không cho thuê. Việc đàm phán mặt bằng thực tế đòi hỏi yếu tố con người và khảo sát trực tiếp.

## 4.3. Hướng phát triển trong tương lai

Để hoàn thiện mô hình và biến hệ thống thành một công cụ SaaS (Software as a Service) thương mại, các hướng nghiên cứu và mở rộng sau đây được đề xuất:

1. **Đa dạng hóa Nguồn Dữ liệu (Data Fusion):** 
   - Tích hợp thêm các API của bên thứ 3 (như Google Places API) để bổ sung và bù đắp các lỗ hổng dữ liệu của OSM.
   - Hợp tác với các nhà mạng viễn thông để mua các gói dữ liệu **Heatmap Lưu lượng Di động (Telco Data)** hoặc dữ liệu mật độ giao thông theo thời gian thực (Real-time Traffic) để có cái nhìn động (dynamic) hơn.
2. **Ứng dụng Trí tuệ Nhân tạo và Machine Learning (AI/ML) — Xây dựng Mô hình Dự báo Doanh số:**
   - *Tối ưu hóa trọng số POI bằng học máy:* Thay vì dùng cơ chế trọng số Heuristic gán bằng tay (1.5, 1.2), có thể sử dụng dữ liệu doanh thu quá khứ của hệ thống cửa hàng Thế Giới Di Động để huấn luyện các mô hình Machine Learning (như XGBoost, Random Forest). Mô hình AI sẽ tự động học được rằng tại một khu vực cụ thể, loại tiện ích nào sẽ tương quan mạnh nhất đến doanh số thiết bị công nghệ.
   - *Phát triển mô hình dự báo doanh số bán hàng (Sales Forecasting):* Đây là hướng mở rộng có **ý nghĩa thực tiễn cao nhất** đối với ban lãnh đạo TOPZONE. Mô hình được phác thảo như sau:

     **Dữ liệu đầu vào (Feature Engineering):** Kết hợp các đặc trưng không gian mà hệ thống hiện tại đã trích xuất được (điểm mật độ KDE, số lượng POI theo từng nhóm trong bán kính 500m, khoảng cách đến đối thủ gần nhất, số lượng đối thủ trong bán kính 1km) với dữ liệu nội bộ doanh nghiệp (doanh thu thực tế hàng tháng của các cửa hàng TOPZONE/TGDĐ hiện hữu trên toàn quốc, diện tích mặt bằng, chi phí thuê, thời gian hoạt động).

     **Pipeline huấn luyện:** Sử dụng doanh thu thực tế của ~100+ cửa hàng hiện hữu của hệ thống MWG làm tập huấn luyện (Training Set). Mỗi cửa hàng sẽ được gắn bộ đặc trưng không gian tương ứng. Mô hình hồi quy (Regression Model) như Gradient Boosting hoặc Neural Network sẽ học mối tương quan: `Doanh_thu_dự_báo = f(KDE_score, POI_features, Competitor_distance, Rent_cost, Area_m2)`.

     **Đầu ra dự kiến:** Thay vì chỉ trả về tọa độ và điểm số trừu tượng (0.0–1.0) như hiện tại, hệ thống sẽ có khả năng trả về một **con số doanh thu dự báo cụ thể bằng VNĐ/tháng** cho mỗi vị trí gợi ý. Ví dụ: *"Vị trí #1 (giao lộ Lê Hồng Phong – Ngô Gia Tự): Doanh thu dự báo 850 triệu VNĐ/tháng, ROI dự kiến hoàn vốn sau 14 tháng"*.

     **Giá trị thực tiễn cho TOPZONE:** Mô hình dự báo doanh số sẽ giải quyết trực tiếp bài toán mà ban lãnh đạo quan tâm nhất — **bài toán tài chính đầu tư (Investment Decision)**. Cụ thể:
     - *Lập luận đầu tư bằng số liệu:* Thay vì trình bày "vị trí này có mật độ nhu cầu cao", phòng phát triển mặt bằng có thể trình lên ban giám đốc: "Vị trí này dự báo doanh thu 850 triệu/tháng, chi phí thuê mặt bằng 120 triệu/tháng, lợi nhuận gộp dự kiến 280 triệu/tháng, thời gian hoàn vốn setup ~14 tháng". Đây là ngôn ngữ mà bộ phận tài chính và ban điều hành có thể ra quyết định ngay lập tức.
     - *So sánh ROI giữa các vị trí:* Khi có nhiều tọa độ tiềm năng, mô hình cho phép xếp hạng chúng theo **chỉ số hoàn vốn đầu tư (ROI)** thay vì chỉ theo điểm mật độ thuần túy — giúp TOPZONE ưu tiên mở cửa hàng tại nơi sinh lời nhanh nhất.
     - *Giảm thiểu rủi ro mở sai vị trí:* Chi phí setup một cửa hàng chuẩn Apple (APR/AAR) tại Việt Nam dao động từ 2–5 tỷ VNĐ. Mô hình dự báo doanh số đóng vai trò như "tấm lá chắn tài chính", cảnh báo sớm những vị trí có mật độ cao nhưng doanh thu dự kiến không đủ bù chi phí vận hành — tình huống mà phân tích mật độ đơn thuần không phát hiện được.
3. **Phát triển Hệ sinh thái Đa nền tảng (Cross-platform):**
   - Xây dựng thêm một ứng dụng di động (Mobile App) dành riêng cho nhân viên đi khảo sát hiện trường. Khi nhân viên đến toạ độ được hệ thống web gợi ý, họ có thể dùng điện thoại chụp ảnh mặt bằng thực tế, check in tọa độ và tải báo cáo về server trung tâm để đánh giá chéo giữa lý thuyết phân tích và thực tế mặt bằng.
4. **Hỗ trợ phân tích Chuỗi Không gian - Thời gian (Spatio-Temporal Analysis):** Xây dựng module có khả năng mô phỏng mức độ cạnh tranh theo chu kỳ nhiều năm, giúp doanh nghiệp thấy được xu hướng dịch chuyển dân cư và quy hoạch đô thị dài hạn.

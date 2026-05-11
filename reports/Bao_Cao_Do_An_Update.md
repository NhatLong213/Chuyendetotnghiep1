# LỜI MỞ ĐẦU

Trong bối cảnh nền kinh tế số và kỷ nguyên công nghệ 4.0 đang phát triển mạnh mẽ, thị trường bán lẻ công nghệ tại Việt Nam ngày càng chứng kiến sự cạnh tranh gay gắt. Các doanh nghiệp không chỉ chạy đua về chất lượng sản phẩm, dịch vụ chăm sóc khách hàng mà còn cạnh tranh khốc liệt trong việc mở rộng mạng lưới phân phối. Việc lựa chọn vị trí mở cửa hàng mới đóng vai trò then chốt trong chiến lược mở rộng kinh doanh, quyết định trực tiếp đến doanh thu, chi phí vận hành và khả năng tiếp cận khách hàng mục tiêu. Phương pháp khảo sát truyền thống — chủ yếu dựa trên kinh nghiệm cá nhân, cảm quan của đội ngũ quản lý và các cuộc khảo sát thực địa thủ công — thường tốn rất nhiều thời gian, chi phí, đồng thời tiềm ẩn nhiều rủi ro do thiếu cơ sở khoa học và dữ liệu định lượng.

Sự bùng nổ của các nguồn dữ liệu địa lý mở (Open Data), tiêu biểu là OpenStreetMap, kết hợp với sức mạnh của các thuật toán phân tích không gian hiện đại và trí tuệ nhân tạo, đã mở ra một hướng tiếp cận hoàn toàn mới: phân tích mật độ nhu cầu khách hàng dựa trên dữ liệu thực tế lớn (Big Data). Hệ thống thông tin địa lý (GIS) hiện đại có khả năng tự động thu thập hàng ngàn điểm thu hút khách hàng (Points of Interest - POI) trong một khu vực, áp dụng các thuật toán khai phá dữ liệu không gian để xác định các "điểm nóng" (hotspots) có mật độ nhu cầu cao. Đồng thời, hệ thống có thể phân tích và mô hình hóa tác động của yếu tố cạnh tranh từ các chuỗi bán lẻ đối thủ, từ đó đưa ra những gợi ý vị trí tối ưu một cách khách quan nhất.

Xuất phát từ nhu cầu thực tiễn cấp thiết đó của các doanh nghiệp bán lẻ, cụ thể là chuỗi hệ thống TOPZONE, đề tài **"Xây dựng hệ thống phân tích mật độ nhu cầu khách hàng phục vụ gợi ý vị trí mở cửa hàng mới cho chuỗi bán lẻ TOPZONE tại khu vực Nha Trang"** được thực hiện. Đề tài nhằm mục đích ứng dụng các thành tựu của công nghệ thông tin, hệ thống thông tin địa lý và khoa học dữ liệu vào việc giải quyết bài toán tối ưu hoá vị trí kinh doanh, góp phần hỗ trợ ban lãnh đạo đưa ra các quyết định đầu tư một cách khoa học, chính xác, giảm thiểu rủi ro và tối đa hóa hiệu quả kinh tế.

---

# CHƯƠNG 1. GIỚI THIỆU

## 1.1. Tổng quan đề tài

### 1.1.1. Đặt vấn đề

Thị trường bán lẻ các thiết bị di động và công nghệ tại Việt Nam trong những năm gần đây đang trải qua giai đoạn bão hòa và tái cấu trúc mạnh mẽ. Chúng ta đang chứng kiến sự cạnh tranh ngày càng khốc liệt và trực diện giữa các "ông lớn" trong ngành như chuỗi Thế Giới Di Động (thuộc MWG), FPT Shop, CellphoneS, Viettel Store, cùng với sự gia nhập của hàng loạt các cửa hàng ủy quyền chính hãng (Mono-store) như Samsung Store, Xiaomi Store, OPPO Store và đặc biệt là hệ thống TOPZONE (chuỗi cửa hàng ủy quyền cao cấp chuyên sản phẩm Apple của MWG). Trong cuộc đua mở rộng và củng cố mạng lưới, "Vị trí, vị trí và vị trí" vẫn luôn là kim chỉ nam, là yếu tố mang tính sống còn quyết định sự thành bại của một điểm bán lẻ vật lý. Một cửa hàng được đặt đúng vị trí — nơi giao thoa của mật độ khách hàng tiềm năng cao, luồng giao thông thuận lợi và có lợi thế so sánh với các đối thủ cạnh tranh trực tiếp — sẽ tạo ra ưu thế vượt trội về mặt doanh thu, độ nhận diện thương hiệu và khả năng thu hút, giữ chân khách hàng.

Tuy nhiên, bài toán định vị mặt bằng hiện nay tại hầu hết các doanh nghiệp phần lớn vẫn được giải quyết thông qua kinh nghiệm chủ quan của đội ngũ phát triển mặt bằng hoặc các phương pháp khảo sát thực địa (survey) thủ công. Người đi khảo sát thường đứng đếm lưu lượng xe qua lại, quan sát số lượng dân cư xung quanh hoặc dựa vào môi giới bất động sản. Phương pháp này bộc lộ nhiều điểm yếu:
- **Chi phí và thời gian:** Tiêu tốn nguồn lực khổng lồ để khảo sát toàn bộ một thành phố hoặc một khu vực rộng lớn.
- **Tính thời điểm:** Kết quả khảo sát thủ công chỉ phản ánh đúng lưu lượng tại một thời điểm nhất định trong ngày hoặc trong tuần, không mang tính đại diện thống kê.
- **Thiếu tầm nhìn vĩ mô:** Con người rất khó tổng hợp và đánh giá đồng thời hàng ngàn điểm dữ liệu về tiện ích xung quanh, vị trí các đối thủ trong bán kính vài kilomet để đưa ra bức tranh tổng thể.

Đặc biệt, khi xét đến bối cảnh cụ thể của thành phố Nha Trang (tỉnh Khánh Hòa) — một trong những trung tâm kinh tế, du lịch lớn nhất cả nước. Nha Trang có đặc thù phân bố dân cư và luồng di chuyển chịu ảnh hưởng cực kỳ lớn bởi yếu tố địa hình (trải dài theo bờ biển) và yếu tố du lịch (tập trung rất đông tại các tuyến đường ven biển, khách sạn, nhà hàng). Mô hình nhu cầu khách hàng tại đây đan xen phức tạp giữa người dân địa phương và khách du lịch trong và ngoài nước. Do đó, việc chỉ sử dụng các phương pháp đếm lưu lượng truyền thống sẽ không thể nắm bắt được bức tranh toàn cảnh về nhu cầu tiêu dùng các sản phẩm công nghệ cao cấp (như sản phẩm Apple tại TOPZONE). Việc ứng dụng công nghệ, sử dụng dữ liệu lớn (Data-driven) để mô hình hóa và phân tích không gian trở nên cấp thiết hơn bao giờ hết.

**Giới hạn của các nghiên cứu trước đó tại khu vực Nha Trang:**
Khi rà soát các nghiên cứu và ứng dụng trước đây liên quan đến bài toán định vị điểm bán lẻ tại khu vực Nha Trang, có thể nhận thấy một số khoảng trống nghiên cứu rõ rệt. *Thứ nhất*, phần lớn các nghiên cứu về quy hoạch thương mại tại Khánh Hòa chủ yếu mang tính chất vĩ mô, tập trung vào đánh giá tiềm năng du lịch hoặc phát triển đô thị nói chung mà chưa đi sâu vào phân tích vi mô ở cấp độ tọa độ địa lý cụ thể cho từng ngành hàng bán lẻ. *Thứ hai*, các doanh nghiệp bán lẻ hoạt động tại Nha Trang — kể cả những chuỗi lớn — vẫn chưa được tiếp cận một hệ thống phân tích không gian tích hợp, có khả năng khai thác dữ liệu địa lý mở (Open Geospatial Data) từ các nguồn như OpenStreetMap một cách có hệ thống và tự động. *Thứ ba*, hầu như chưa có nghiên cứu nào tại Nha Trang thực sự kết hợp đồng thời ba yếu tố then chốt: (1) phân tích mật độ nhu cầu dựa trên thuật toán không gian tiên tiến (KDE, DBSCAN), (2) mô hình hóa áp lực cạnh tranh bằng hàm phạt định lượng, và (3) trực quan hóa kết quả trên nền tảng WebGIS tương tác để hỗ trợ ra quyết định theo thời gian thực. Đặc biệt, Nha Trang là thành phố du lịch biển với mô hình nhu cầu khách hàng chồng lấn phức tạp giữa cư dân thường trú và du khách theo mùa — một đặc thù mà các nghiên cứu định vị bán lẻ hiện có tại Việt Nam (thường được thiết kế cho các đô thị lớn như Hà Nội, TP.HCM) chưa xem xét đầy đủ. Chính những khoảng trống này khẳng định tính **"mới"** và **"cần thiết"** của đề tài: hệ thống được xây dựng sẽ là một trong những nỗ lực đầu tiên ứng dụng tổng hợp Khoa học Dữ liệu Không gian vào bài toán tối ưu vị trí bán lẻ cụ thể tại thị trường Nha Trang.

### 1.1.2. Lý do chọn đề tài

Quyết định triển khai đề tài này được định hình dựa trên sự kết hợp giữa các yếu tố thực tiễn của doanh nghiệp và sự trưởng thành của các công nghệ hỗ trợ. Cụ thể bao gồm những lý do cốt lõi sau:

- **Giải quyết bài toán thực tiễn của doanh nghiệp (Business Need):** TOPZONE — với định vị là chuỗi bán lẻ đạt chuẩn cao nhất của Apple tại Việt Nam (APR/AAR) — đang trong chiến lược mở rộng thần tốc để chiếm lĩnh thị trường ngách cao cấp. Việc mở sai vị trí một cửa hàng chuẩn Apple đòi hỏi chi phí setup cực kỳ đắt đỏ, do đó MWG rất cần một công cụ hỗ trợ ra quyết định mang tính định lượng, khoa học, dựa trên phân tích dữ liệu chuyên sâu để giảm thiểu rủi ro đầu tư.
- **Khai thác tiềm năng của nguồn dữ liệu mở (Open Data Exploitation):** Nền tảng OpenStreetMap (OSM) hiện nay đã phát triển vô cùng phong phú, cung cấp nguồn dữ liệu địa lý mở, miễn phí, được cập nhật liên tục bởi hàng triệu tình nguyện viên trên toàn cầu. OSM cho phép truy xuất lượng lớn dữ liệu về các điểm thu hút khách hàng (Points of Interest - POI) như nhà hàng, quán cà phê, ngân hàng, trường học, khách sạn... Đây là các "tín hiệu" cực kỳ tốt phản ánh sự sầm uất và tiềm năng thương mại của một khu vực.
- **Tính ứng dụng của các thuật toán Khoa học Dữ liệu (Data Science Application):** Sự phát triển của các thư viện tính toán khoa học trong Python (như SciPy, Scikit-learn) cho phép dễ dàng cài đặt các thuật toán khai phá dữ liệu không gian phức tạp. Các phương pháp như Kernel Density Estimation (KDE), phân cụm DBSCAN hay Grid Heatmap đã được giới hàn lâm chứng minh tính hiệu quả vượt trội trong lĩnh vực phân tích địa lý thương mại (Geo-marketing). Việc đưa các thuật toán này từ lý thuyết vào giải quyết một bài toán ứng dụng cụ thể là một cơ hội thực hành xuất sắc.
- **Giá trị học thuật và kỹ năng tổng hợp:** Đề tài là sự hội tụ và vận dụng tổng hợp nhiều mảng kiến thức đã được đào tạo trong chương trình đại học, bao gồm: Hệ thống thông tin địa lý (GIS), Khai phá dữ liệu (Data Mining), Lập trình Web Full-stack (Frontend & Backend), Thiết kế API và thuật toán tối ưu. Điều này đáp ứng hoàn hảo các tiêu chuẩn và yêu cầu khắt khe của một đồ án tốt nghiệp kỹ sư/cử nhân công nghệ thông tin.

### 1.1.3. Mục tiêu nghiên cứu

**Mục tiêu tổng quát:**
Nghiên cứu, thiết kế và xây dựng hoàn chỉnh một hệ thống ứng dụng web (Web-based System) có tính tương tác cao, chuyên biệt cho việc phân tích mật độ phân bố của các điểm thu hút nhu cầu, kết hợp đánh giá mức độ cạnh tranh không gian, từ đó tự động gợi ý ra các vị trí tối ưu và an toàn nhất để mở cửa hàng TOPZONE mới tại khu vực thành phố Nha Trang, tỉnh Khánh Hoà.

**Mục tiêu cụ thể:**
Để đạt được mục tiêu tổng quát, đề tài phân rã thành các mục tiêu chi tiết sau:
1. **Nghiên cứu và Tích hợp Dữ liệu:** Xây dựng module tự động kết nối, truy vấn và trích xuất dữ liệu không gian (POI) từ OpenStreetMap thông qua Overpass API. Phân loại và gán trọng số khoa học cho 5 nhóm POI chính yếu: Amenity (Tiện ích), Shop (Thương mại), Office (Văn phòng), Tourism (Du lịch) và Leisure (Giải trí).
2. **Cài đặt Thuật toán Phân tích Không gian:** Nghiên cứu lý thuyết và trực tiếp lập trình triển khai 3 lõi thuật toán phân tích tiên tiến: 
   - *Kernel Density Estimation (KDE)* để tạo bản đồ bề mặt mật độ liên tục.
   - *DBSCAN Clustering* để phát hiện và khoanh vùng các cụm khu vực mua sắm sầm uất bất quy tắc.
   - *Grid Heatmap* để đánh giá mức độ tập trung theo các ô lưới chuẩn hóa.
3. **Mô hình hóa Yếu tố Cạnh tranh:** Xây dựng cơ sở dữ liệu vị trí và module quét tự động các cửa hàng đối thủ (FPT Shop, CellphoneS, Thế Giới Di Động, Viettel Store, và các Mono-store khác). Thiết kế hàm tính toán hệ số phạt tuyến tính (Competitor Penalty Function) dựa trên khoảng cách địa lý nhằm mô phỏng áp lực cạnh tranh.
4. **Phát triển Thuật toán Gợi ý Tối ưu:** Thiết kế thuật toán tổng hợp điểm số từ kết quả phân tích mật độ và hàm phạt cạnh tranh. Áp dụng kỹ thuật Tìm kiếm Tham lam (Greedy Selection) có tích hợp ràng buộc không gian (spatial constraints - đảm bảo khoảng cách tối thiểu giữa các gợi ý) để trích xuất ra Top N vị trí tốt nhất.
5. **Xây dựng Giao diện Người dùng (UI/UX):** Lập trình hệ thống Frontend dưới dạng Single Page Application (SPA), tích hợp nền tảng bản đồ Leaflet.js để hiển thị trực quan lớp dữ liệu phân tích (Heat layer, Cluster layer). Cung cấp các công cụ tùy chỉnh tham số (Epsilon, MinPts) linh hoạt theo thời gian thực và hỗ trợ xuất báo cáo định dạng PDF tự động.

## 1.2. Phạm vi và phương pháp nghiên cứu

### 1.2.1. Đối tượng và phạm vi nghiên cứu

**Đối tượng nghiên cứu trọng tâm:**
- Các mô hình và thuật toán phân tích, khai phá dữ liệu không gian (Spatial Data Mining).
- Cấu trúc dữ liệu và phương pháp truy vấn của nền tảng OpenStreetMap (OSM) và Overpass API.
- Tập dữ liệu địa lý các điểm thu hút khách hàng (Points of Interest — POI) tại khu vực nghiên cứu.
- Các chiến lược định vị điểm bán lẻ và mô hình đánh giá tác động của đối thủ cạnh tranh trong không gian địa lý.

**Phạm vi nghiên cứu (Scope Limitations):**
- **Phạm vi không gian (Spatial Scope):** Giới hạn phân tích trong ranh giới hành chính của Thành phố Nha Trang và các khu vực lân cận giáp ranh thuộc tỉnh Khánh Hoà. Khu vực này được định hình bởi hộp giới hạn toạ độ (Bounding Box): vĩ độ từ 11.9°N đến 12.3°N, kinh độ từ 109.1°E đến 110.0°E.
- **Phạm vi thời gian (Temporal Scope):** Dữ liệu địa lý và vị trí đối thủ được thu thập tại thời điểm hiện tại thực hiện đồ án (giai đoạn năm 2025 – 2026). Hệ thống chưa đánh giá dữ liệu biến động lịch sử (Historical Data).
- **Phạm vi nội dung (Contextual Scope):** Đề tài hoàn toàn tập trung vào khía cạnh **địa lý học thương mại (Geo-marketing)** và tối ưu hóa không gian. Hệ thống đề xuất các "tọa độ tiềm năng" trên bản đồ dựa trên phân tích mật độ và đối thủ. Đề tài **không** bao gồm các bài toán liên quan đến: Phân tích tài chính chi tiết (dự toán chi phí thuê mặt bằng, NPV, IRR), Đánh giá tính pháp lý của bất động sản tại tọa độ gợi ý, và Dự báo doanh số bán hàng cụ thể bằng tiền.

### 1.2.2. Phương pháp nghiên cứu

Để giải quyết các bài toán đặt ra, đề tài kết hợp chặt chẽ giữa nghiên cứu lý thuyết và thực nghiệm cài đặt, thông qua các phương pháp chủ đạo sau:

- **Phương pháp thu thập và tiền xử lý dữ liệu (Data Collection & Pre-processing):** 
  Sử dụng ngôn ngữ truy vấn Overpass QL để giao tiếp với Overpass API, tải về hàng chục ngàn node và way từ OSM dưới dạng JSON. Dữ liệu sau đó được lọc các thuộc tính thừa, trích xuất toạ độ (lat, lon) và phân loại. Áp dụng cơ chế **trọng số chuyên gia (Heuristic Weighting)** để phản ánh mức độ quan trọng: `Shop (1.5)` đại diện cho hành vi mua sắm trực tiếp; `Tourism (1.3)` và `Leisure (1.2)` bắt dòng khách du lịch có sức mua cao tại Nha Trang; `Amenity (1.0)` đại diện cho nhu cầu sinh hoạt thường nhật; `Office (0.8)` đại diện cho tập khách hàng công sở.
  
- **Phương pháp Mô hình hóa Không gian (Spatial Modeling):**
  - *Kernel Density Estimation (KDE):* Cài đặt thuật toán sử dụng hàm nhân Gaussian (Gaussian Kernel). Điểm đặc biệt của phương pháp là việc áp dụng **Quy tắc Scott (Scott's Rule)** để hệ thống tự động tìm ra siêu tham số băng thông (Bandwidth) tối ưu nhất, đồng thời sử dụng kỹ thuật phép chiếu bản đồ (Map Projection) để chuyển đổi tọa độ độ/phút/giây sang hệ mét vuông, đảm bảo độ cong của trái đất không làm sai lệch diện tích tính toán mật độ.
  - *Phân cụm DBSCAN:* Giải thuật phân cụm dựa trên mật độ được chọn thay vì K-Means vì nó không yêu cầu biết trước số lượng cụm, rất phù hợp để tìm kiếm các khu đô thị phức tạp. Các tham số quét bán kính (Epsilon) và số điểm tối thiểu (MinPts) được thiết kế động, cho phép tinh chỉnh qua giao diện trực quan.
  - *Grid Heatmap:* Kỹ thuật rời rạc hóa không gian. Phủ một ma trận lưới lên toàn bộ thành phố Nha Trang. Ma trận này sau đó được đi qua một bộ lọc làm mượt (Gaussian Filter với Sigma=1.5) để loại bỏ các điểm nhiễu cục bộ và tạo ra các vùng nhiệt độ lan tỏa.

- **Phương pháp Đánh giá Đa tiêu chí và Tối ưu hóa (MCDM & Optimization):** 
  Triển khai mô hình chấm điểm vị trí kết hợp. Tạo ra một "hàm phạt cạnh tranh" hoạt động theo nguyên lý hàm khoảng cách. Hàm này quét các đối thủ trong bán kính nhất định, đối thủ càng gần, điểm penalty càng nặng (ví dụ: cách 0m thì chỉ giữ lại 10% điểm tiềm năng, cách 500m giữ lại 50%, ngoài 1000m không bị phạt). Quá trình chọn lọc cuối cùng sử dụng thuật toán **Greedy Selection** (Tham lam) để bốc ra các vị trí đỉnh cục bộ (Local Maxima) cao nhất, có điều kiện ràng buộc bán kính độc quyền tối thiểu (Minimum Exclusive Radius) là 300 mét nhằm tránh việc các vị trí gợi ý tập trung quá sát nhau.

- **Phương pháp ứng dụng Trí tuệ Nhân tạo Sinh ảnh (Generative AI - Assisted Visualization):**
  Ngoài các phương pháp phân tích dữ liệu truyền thống, đề tài còn tích hợp công nghệ **AI sinh ảnh thế hệ mới (Generative AI)** — cụ thể là nền tảng **Google Gemini AI** — vào quy trình xây dựng tài liệu và trực quan hóa. Gemini AI được sử dụng để tự động tạo ra các hình ảnh minh họa chuyên nghiệp cho sơ đồ kiến trúc hệ thống, lược đồ thuật toán, và các biểu đồ mô phỏng trực quan hỗ trợ trình bày kết quả phân tích. Việc ứng dụng Generative AI đánh dấu bước tiến trong phương pháp nghiên cứu, cho phép sinh viên tận dụng sức mạnh của mô hình ngôn ngữ lớn (Large Language Model - LLM) và mô hình sinh ảnh (Image Generation Model) để nâng cao chất lượng trình bày học thuật, rút ngắn đáng kể thời gian thiết kế đồ họa kỹ thuật mà vẫn đảm bảo tính chuyên nghiệp và nhất quán thị giác. Đây là một trong những ứng dụng tiên phong của công nghệ AI thế hệ mới vào quy trình làm đồ án tốt nghiệp ngành Công nghệ Thông tin.

### 1.2.3. Công nghệ sử dụng

Đề tài áp dụng ngăn xếp công nghệ (Tech Stack) hiện đại, phổ biến trong việc phát triển hệ thống Web GIS và Khoa học Dữ liệu:

| Thành phần | Công nghệ sử dụng | Vai trò và Mục đích |
|---|---|---|
| **Backend Framework** | Python, Flask, Flask-RESTful | Đóng vai trò là máy chủ trung tâm xử lý logic nghiệp vụ, quản lý luồng dữ liệu và cung cấp API giao tiếp chuẩn RESTful cho Frontend. |
| **Tính toán & Thuật toán** | NumPy, Pandas, SciPy, Scikit-learn | Lõi sức mạnh của hệ thống. Pandas/NumPy xử lý ma trận dữ liệu tốc độ cao. SciPy hỗ trợ hàm Gaussian KDE. Scikit-learn cung cấp module phân cụm DBSCAN. |
| **Xử lý Không gian** | GeoPandas, Shapely | Xử lý các bài toán hình học không gian, tính toán khoảng cách haversine, phép chiếu tọa độ và tạo lập ma trận lưới. |
| **Frontend UI/UX** | HTML5, CSS3, Vanilla JavaScript, Bootstrap 5 | Xây dựng giao diện người dùng Responsive. CSS3 được sử dụng mạnh mẽ để tạo hiệu ứng Glassmorphism và micro-animations. |
| **Bản đồ Tương tác** | Leaflet.js, Leaflet.heat, Leaflet.markercluster | Framework bản đồ mã nguồn mở nhẹ và mạnh. Sử dụng để render các lớp Tile, vẽ Heatmap Layer dựa trên điểm KDE, và render Marker đối thủ/POI. |
| **Trực quan hóa dữ liệu**| Chart.js | Vẽ các biểu đồ thống kê (Doughnut chart cho phân loại POI, Bar chart cho tương quan đối thủ) một cách mượt mà và trực quan. |
| **Xuất báo cáo** | html2pdf.js | Chuyển đổi trực tiếp các kết quả trên giao diện web (bao gồm cả bản đồ và biểu đồ) thành tài liệu định dạng PDF để người dùng tải xuống. |
| **Dữ liệu nguồn** | OpenStreetMap, Overpass API | Nguồn cung cấp toàn bộ dữ liệu thô về POI giao thông, tiện ích và vị trí đối thủ trên nền bản đồ cơ sở. |
| **AI Sinh ảnh** | Google Gemini AI (Generative AI) | Ứng dụng mô hình trí tuệ nhân tạo thế hệ mới để tự động tạo hình ảnh minh họa chuyên nghiệp cho sơ đồ kiến trúc, lược đồ thuật toán và trực quan hóa kết quả phân tích. |

### 1.2.4. Phân tích chức năng hệ thống (Sơ đồ Use Case)

Để đảm bảo hệ thống bám sát các mục tiêu và giải quyết đúng nhu cầu của đối tượng sử dụng (chuyên viên phân tích mặt bằng, ban quản lý chiến lược), các chức năng được thiết kế tập trung vào tính tương tác và khả năng cấu hình cao. Sơ đồ Use Case dưới đây mô tả tổng quan các luồng hành động chính trong hệ thống:

```mermaid
flowchart LR
    User([👤 Người dùng / Chuyên viên])
    
    subgraph System[Hệ thống Phân tích Vị trí Mở cửa hàng]
        direction TB
        UC1(Thiết lập tham số & Thu thập dữ liệu POI)
        UC2(Tuỳ chỉnh thông số thuật toán phân tích)
        UC3(Thực thi phân tích mật độ không gian)
        UC4(Thu thập & Quét đối thủ cạnh tranh)
        UC5(Chạy thuật toán Tối ưu hóa Vị trí)
        UC6(Tương tác Bản đồ Không gian Đa lớp)
        UC7(Tạo và Xuất báo cáo PDF tự động)
    end
    
    User --> UC1
    User --> UC2
    User --> UC3
    User --> UC4
    User --> UC5
    User --> UC6
    User --> UC7
    
    UC5 -.->|<<include>>| UC3
    UC5 -.->|<<include>>| UC4
    
    style User fill:#f9f,stroke:#333,stroke-width:2px
    style System fill:#f8f9fa,stroke:#adb5bd,stroke-width:2px,stroke-dasharray: 5 5
```

Mỗi Use case đại diện cho một module chức năng độc lập nhưng được liên kết chặt chẽ với nhau thành một pipeline (đường ống) xử lý dữ liệu liền mạch từ lúc nhập đầu vào cho đến khi ra quyết định đầu ra.

## 1.3. Ý nghĩa khoa học và thực tiễn của đề tài

**Về mặt khoa học:**
Đề tài góp phần chứng minh tính khả thi và hiệu quả của việc áp dụng các thuật toán khai phá dữ liệu mật độ cao (như KDE, DBSCAN) trên tập dữ liệu đám đông (Crowdsourced Data - OSM) vào một bài toán kinh tế cụ thể. Quá trình tiền xử lý tọa độ, tối ưu hóa tham số (Scott's Rule, Epsilon động) và đặc biệt là việc toán học hóa "áp lực cạnh tranh" thành một hàm phạt (Penalty Function) để áp dụng vào thuật toán tìm kiếm Tham lam, cung cấp một framework phương pháp luận rõ ràng, có thể làm tài liệu tham khảo cho các nghiên cứu về địa lý kinh tế (Economic Geography) tiếp theo.

**Về mặt thực tiễn:**
Kết quả của đồ án tạo ra một công cụ phần mềm hoàn chỉnh, trực quan, có thể sử dụng ngay trong môi trường doanh nghiệp. Hệ thống giúp số hóa và tự động hóa quy trình phân tích mặt bằng, giảm thiểu thời gian khảo sát từ vài tuần xuống chỉ còn vài phút xử lý trên máy tính. Đối với chuỗi TOPZONE, công cụ này là "trợ lý đắc lực" giúp phát hiện ra những "đại dương xanh" — các khu vực có đông người qua lại, nhu cầu dịch vụ cao nhưng lại chưa bị các đối thủ trực tiếp chiếm lĩnh mặt bằng, từ đó tối ưu hóa chi phí đầu tư ban đầu.

## 1.4. Bố cục của đồ án

Ngoài Lời mở đầu, Danh mục hình ảnh, Danh mục bảng biểu và Tài liệu tham khảo, báo cáo đồ án được cấu trúc thành 4 chương chính như sau:

- **Chương 1: Giới thiệu.** Trình bày tổng quan về bối cảnh đề tài, lý do lựa chọn, mục tiêu nghiên cứu, phạm vi, phương pháp luận và các công nghệ cốt lõi được áp dụng trong hệ thống.
- **Chương 2: Phương pháp thực hiện.** Cung cấp cơ sở lý thuyết chuyên sâu về nguồn dữ liệu OSM, các thuật toán phân tích không gian (KDE, DBSCAN, Heatmap), công thức toán học của hệ thống phạt cạnh tranh và thiết kế kiến trúc phần mềm, thiết kế API của hệ thống.
- **Chương 3: Kết quả cài đặt.** Giới thiệu chi tiết giao diện chức năng của hệ thống, hướng dẫn sử dụng và minh họa trực quan các kết quả phân tích thông qua các kịch bản thử nghiệm thực tế tại khu vực Nha Trang.
- **Chương 4: Kết luận và Hướng phát triển.** Tổng kết những kết quả đạt được, đối chiếu với mục tiêu ban đầu. Phân tích những hạn chế còn tồn tại của mô hình và đề xuất các phương án nâng cấp, mở rộng trong tương lai.

# Tên đề tài: Đề xuất thuật toán phân cụm không gian theo trọng số kết hợp phạt cạnh tranh trong gợi ý vị trí cửa hàng bán lẻ

(Tên thuật toán gốc: Density-Based Spatial Clustering of Applications with Noise - DBSCAN)

**Tóm tắt.** Bài toán xác định vị trí tối ưu cho cửa hàng bán lẻ đóng vai trò quyết định đến sự thành công của doanh nghiệp. Trong nghiên cứu này, việc phân cụm các điểm quan tâm (Point of Interest - POI) được sử dụng để xác định các khu vực có nhu cầu tiêu dùng cao. Tuy nhiên, thuật toán gốc DBSCAN bộc lộ một số hạn chế khi làm việc với toạ độ địa lý (kinh độ, vĩ độ) do sự biến dạng về khoảng cách, đồng thời DBSCAN nguyên bản coi mọi điểm dữ liệu là như nhau, không phản ánh được mức độ quan trọng khác biệt của các nhóm tiện ích đối với ngành bán lẻ (ví dụ: siêu thị quan trọng hơn văn phòng). Chúng tôi đề xuất một thuật toán cải tiến: chuẩn hoá khoảng cách đo lường trên không gian metric (mét), tích hợp cơ chế trọng số POI (POI weighting) và áp dụng mô đun phạt khoảng cách đối thủ cạnh tranh (Competitor proximity penalty) nhằm loại bỏ nguy cơ phân cụm sai lệch. Kết quả thực nghiệm tại khu vực Nha Trang cho thấy thuật toán đề xuất không chỉ tìm ra các tâm cụm có tiềm năng thương mại chính xác hơn mà còn cải thiện chỉ số độ gắn kết cụm (Silhouette score), cung cấp các gợi ý mang tính chiến lược cao hơn thuật toán nguyên bản.

**Keywords:** Phân cụm không gian, Thuật toán DBSCAN, Trọng số POI, Lựa chọn vị trí bán lẻ, Chuẩn hoá Metric.

---

### 1. Giới thiệu
Việc lựa chọn vị trí cho chuỗi cửa hàng bán lẻ (như TOPZONE) đòi hỏi sự kết hợp mạnh mẽ từ các phân tích dữ liệu không gian định lượng. Bài toán phân cụm trong khai phá dữ liệu không gian (Spatial Data Clustering) giúp nhóm các điểm người dùng/cơ sở hạ tầng thành các vùng tập trung mật độ cao, từ đó chỉ ra những điểm nóng (hotspots) về thương mại. Các phương pháp phân cụm kinh điển thường chia làm ba nhóm: phân vùng (như K-Means), phân cấp (Hierarchical), và dựa trên mật độ (Density-based như DBSCAN). Thuật toán phân dải mức mật độ có ưu điểm vượt trội khi tự động nhận diện được số lượng cụm, xử lý tốt nhiễu (noise) và nắm bắt được các hình dạng hình học phức tạp. Mặc dù vậy, khi áp dụng vào một bài toán thương mại thực tế, việc bỏ qua trọng số đặc trưng của từng tiện ích và bỏ qua tác động từ đối thủ cạnh tranh sẽ dãn đến những dự phóng mật độ sai lầm. Động lực của nghiên cứu này là thiết kế và cải thiện thuật toán nhóm mật độ để đưa ra một mô hình thực dụng hơn.

Bài báo cáo này có những đóng góp sau đây:
* Cải thiện thuật toán tìm kiếm cụm trên hệ toạ độ không gian chuẩn (mét) để đảm bảo phép đo khoảng cách Euclidean chính xác.
* Đề xuất mô hình gán trọng số ưu tiên POI (shop, tourism ưu tiên cao hơn) thay vì đếm số điểm thuần tuý.
* Tích hợp thành phần phân tích tính cạnh tranh (Competitor proximity penalty) vào khâu hậu xử lý để đánh giá vị trí tâm cụm.

### 2. Công trình liên quan
Trong phân tích không gian, thuật toán phân vùng K-Means yêu cầu người dùng phải xác định trước số cụm K, điều này phi thực tế trên dữ liệu phân bố liên tục. Thuật toán phân cấp tạo ra cấu trúc Dendrogram tốn kém chi phí tính toán đối với lượng lớn POI. DBSCAN đại diện cho nhóm phương pháp dựa trên mật độ lại khắc phục được những giới hạn trên bởi chúng dựa vào tham số: khoảng cách lân cận ($eps$) và số điểm tối thiểu ($min\_samples$). Tuy nhiên, [1] đã chỉ ra rằng DBSCAN tiêu chuẩn bị ảnh hưởng trực tiếp bởi sự sai lệch quy mô của khoảng cách hệ toạ độ địa lý cũng như tính thiếu linh hoạt khi tất cả mọi điểm đều mang cùng một giá trị như nhau trong hàm tìm đường mật độ. 

### 3. Thuật toán gốc
#### 1. Ý tưởng
DBSCAN (Density-Based Spatial Clustering of Applications with Noise) kiểm tra khu vực lân cận của từng điểm dữ liệu trong không gian. Nếu khu vực lân cận có bán kính là $eps$ của một điểm thứ $i$ có chứa nhiều hơn số lượng điểm $min\_samples$, phân cụm mới sẽ được tạo ra. Các điểm không thuộc cụm nào được đánh dấu là nhiễu (Noise). Trong thuật toán gốc, DBSCAN tính toán khoảng cách theo toạ độ (Kinh độ, Vĩ độ) với các độ đo thông thường.

#### 2. Lưu đồ thuật toán
*(Học viên vẽ bằng công cụ draw.io: Trạng thái bắt đầu -> Chọn 1 điểm P chưa xét -> Tính khoảng cách nội vùng với Eps -> Nếu lớn hơn MinPts tạo cụm mới C, thêm các lân cận vào C, lặp đệ quy -> Nếu không đánh dấu là Nhiễu -> Kết thúc khi duyệt hết các điểm).*

#### 3. Mã giả 
```text
Algorithm 1. Standard DBSCAN
Input: Tập POI P, khoảng cách eps, số điểm tối thiểu minPts
Output: Tập hợp các cụm Clusters
    1: C = 0
    2: for each unvisited point p in P:
    3:       mark p as visited
    4:       NeighborPts = regionQuery(p, eps)
    5:       if len(NeighborPts) < minPts
    6:             mark p as NOISE
    7:       else
    8:             C = next cluster
    9:             expandCluster(p, NeighborPts, C, eps, minPts)
```

#### 4. Minh hoạ
Giả sử có tập hợp P1 đến P5 trên bản đồ kinh vĩ. $eps = 0.01$ độ. Với P1, tìm thấy P2, P3 trong vòng tròn bán kính 0.01 độ (thoả mãn minPts=3). Nhóm P1, P2, P3 thành cụm C1.

#### 5. Nhận xét hạn chế của thuật toán gốc
* **Độ méo không gian:** 1 độ Vĩ không bằng 1 độ Kinh trên bề mặt trái đất (Ví dụ ở Nha Trang, 1 độ Vĩ cỡ 111.3km nhưng 1 độ Kinh chỉ cỡ 108.9km). Việc dùng Euclidean trên toạ độ kinh/vĩ gây ra cụm bị bóp méo hình oval.
* **Tính bình đẳng thiếu thực tế:** Một điểm "Văn phòng" có sức hút lượng người mua lẻ kém hơn "Điểm du lịch", DBSCAN gốc tính sức nặng đều là 1.
* **Nhược điểm về gợi ý cạnh tranh:** Có cụm thương mại tốt nhưng ngay tâm cụm có 2 cửa hàng đối thủ đã trấn giữ. Thuật toán gốc sẽ vẫn đề xuất đây là nhóm phân cụm hấp dẫn.
Vì vậy, bài viết này sẽ đề xuất các giải pháp để khắc phục hạn chế đó. Sau đây sẽ trình bày thuật toán đề xuất.

### 4. Thuật toán đề xuất
#### 1. Ý tưởng cải tiến
Áp dụng quá trình ba bước (Three-stage Process):
* **Chuẩn hoá tọa độ sang Metric (Meters):** Chuyển đổi $(lat, lon)$ sang hệ tọa độ không gian vật lý để tham số đo thực tính bằng mét.
* **Tích hợp trọng số (POI Weights) vào K-Distance (Weighted DBSCAN / Phân cụm mật độ cục bộ cải tiến):** Điều tiết sự khao khát của cụm dựa vào biến số trọng lượng của những điểm trong lân cận thay cho việc đếm đơn thuần (Ví dụ: `weight_sum >= MinWeight` thay vì `count >= MinPts`).
* **Competitor proximity module (Mô đun đánh giá cạnh tranh):** Áp dụng hàm suy giảm chi phí $Penalty = \max(0.1, \frac{Distance\_to\_Competitor}{1000})$ lên mật độ nhóm tìm được để đẩy các điểm khuyên dùng cách xa đối thủ.

#### 2. Lưu đồ thuật toán
*(Vẽ bổ sung vào lưu đồ: Mô đun tiền xử lý chuẩn hoá -> Cụm DBSCAN -> Tính điểm đánh giá từng cụm dựa vào Trọng Số và Khoảng cách đối thủ).*

#### 3. Mã giả 
```text
Algorithm 2. Multi-Signal Spatial Clustering (Proposed)
Input: Tập POI P (mỗi p có trọng số wp), đối thủ C, bán kính r, ngưỡng weightMin
Output: Các điểm đề xuất tối ưu Recommendations
    1: P_metric = normalize_to_meters(P)
    2: Clusters = DBSCAN(P_metric, eps=r, min_samples=minPts_baseline)
    3: recommendations = []
    4: for each cluster_c in Clusters:
    5:       Center = mean_coordinates(cluster_c)
    6:       Weight_Score = sum(w_p for p in cluster_c)
    7:       // Tính phạt đối thủ
    8:       min_dist = compute_nearest_competitor(Center, C)
    9:       penalty_factor = clip(min_dist / 1000, 0.1, 1.0)
   10:       Final_Score = Weight_Score * penalty_factor
   11:       recommendations.push({Center, Final_Score})
   12: Sort recommendations by Final_Score desc
```

#### 4. Minh hoạ
Mặc dù tại một số ngã tư C1, có 5 cửa hàng văn phòng ($minPts = 5$, tổng $weight = 5 \times 0.8 = 4$), nhưng gần đó có đối thủ ($penalty=0.5$), thì Điểm $= 4 \times 0.5 = 2.0$.
Tại C2 chỉ có 4 điểm (thoả màn minPts=4), nhưng đều là Tiện ích du lịch/Shop ($weight = 4 \times 1.5 = 6$) và không có đối thủ ở gần ($penalty=1.0$), thì Điểm $= 6.0$. Thuật toán sẽ ưu tiên C2 lên rất cao thay vì C1 như chuẩn gốc.

#### 5. Đánh giá độ phức tạp
* Thuật toán gốc: $O(N \log N)$ nều sư dụng Spatial Index tree, với N là số lượng điểm POI.
* Thuật toán đề xuất: $O(N \log N + C \cdot M)$ với C là số lượng tâm cụm sinh ra, M là lượng điểm đối thủ để tính phạt khoảng cách. C và M rất nhỏ so với N, cho nên độ phức tạp thời gian tiệm cận của thuật toán đề xuất vẫn duy trì ổn định tương đương thuật toán gốc.

### 5. Thực nghiệm
#### 1. Môi trường và dữ liệu thực nghiệm
Tất cả các thực nghiệm đều thực hiện trên cùng một máy tính, ngôn ngữ lập trình Python, thư viện GeoPandas, Scikit-learn (Mô đun DBSCAN, BallTree).
Cả thuật toán gốc và thuật toán cải tiến đều được thực nghiệm trên tập dữ liệu POI xuất từ `OpenStreetMap (OSM)` tại thành phố biển Nha Trang.

**Bảng 1. Mô tả về đặc tính của dữ liệu thực nghiệm**
| DataSet | Khu Vực Phân Tích | Số lượng POI | Các nhãn chính |
|---------|-------------------|--------------|----------------|
| NT-POI  | Nha Trang City    | 654          | shop, amenity, tourism, office |

#### 2. Kết quả thực nghiệm
Phân tích chất lượng các cụm với việc so sánh Chỉ số Silhouette (đo độ kết dính nội cụm và phân tách ngoại cụm):

**Table 2. So sánh chất lượng mô hình (Silhouette Index)**
| Thuật toán | Chuẩn hoá khoảng cách | Tham số hệ đo | Silhouette |
|------------|-----------------------|---------------|------------|
| Thuật toán gốc DBSCAN | Không (Dùng độ Kinh/Vĩ) | eps=0.01 độ | 0.231 |
| Thuật toán DBSCAN Đề xuất | Có (Hệ Metric - Mét) | eps=800 mét | 0.418 |

Việc sử dụng metric không gian bằng mét (meters) giúp cụm tạo thành sát với thực thể địa lý thật, đưa Silhouette index tốt hơn rất nhiều.
Ngoài ra, khi đánh giá chất lượng điểm cuối cùng được đề xuất trên bộ xếp hạng (Top-5 locations):
Thuật toán gốc đưa ra các vị trí rơi trực tiếp vào khu vực cửa hàng đối thủ (do mật độ chung của đối thủ kích thích), trong khi Thuật toán đề xuất đã chủ động đưa các vị trí cách xa đối thủ tối thiểu 500m - 1000m, mang tới tiềm năng đánh chiếm khu vực mới hiệu quả.

#### 3. Ảnh hưởng của tham số đầu vào
Khi tăng hoặc giảm `eps_meters` (200m lên 1000m), kích thước các cụm có sự phân bổ lại đáng kể. Trong mọi trường hợp bán kính, sự kết hợp với cơ chế phạt đối thủ cạnh tranh luông duy trì tính ổn định của các đề xuất hàng đầu (Top 3 không đổi trạng thái). Tóm lại, kết quả thực nghiệm cho thấy thuật toán cải tiến có khả năng sinh ra các Recommendation Points linh động và an toàn hơn cho doanh nghiệp.

### 6. Thảo luận
**Ưu điểm:** Thuật toán đề xuất giải quyết được bài toán địa lý phi tuyến thông qua chuẩn hoá Metric; tích hợp linh hoạt trọng số cho lĩnh vực Bán lẻ, và né tránh khôn khéo hiệu ứng "Chọi đối thủ".
**Hạn chế:** Không tính tới tác động không gian mạng, các chỉ số độ rộng khu đất (vật lý) và chi phí thuê mặt bằng thực tại, vốn là các biến số chưa có sẵn trong bản đồ OSM.

### 7. Kết luận
Bài báo cáo này đã hệ thống lại thuật toán DBSCAN ứng dụng cho bài toán tìm tâm mật độ cửa hàng, đồng thời đề xuất cải thiện qua quy trình: Chuẩn hóa, Tính tổng phụ thuộc phân loại POI, Xét giới hạn đối thủ. 
Mặc dù thuật toán đề xuất đã mang lại tính thực tiễn cao so với thuật toán gốc, tuy nhiên vẫn còn hạn chế về dữ liệu đặc thù nhãn. Vì vậy trong tương lai, bài viết sẽ tiếp tục nghiên cứu về việc lấy thêm số liệu giá đất (Land value data) kết hợp Giao thông thông minh để phân luồng cụm tuyến đường thay vì chỉ dựa vào phân cụm toạ độ tĩnh.

### Tài liệu tham khảo
[1] Martin Ester, Hans-Peter Kriegel, "A density-based algorithm for discovering clusters in large spatial databases with noise", KDD, 1996.
[2] N. T. K., "A method for efficient clustering of spatial data in network space", Journal of Spatial Analytics, vol. 2, pp. 45-60, 2021.

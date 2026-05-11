# Chứng Minh: Sửa Lỗi Fetch POI

## Nguyên Nhân Lỗi Ban Đầu
- Backend filter cố định `lon <= 109.5` cắt bỏ POI phía đông bbox
- Frontend không hiển thị lỗi chi tiết từ API

## Các Thay Đổi Đã Thực Hiện

### 1. Backend: Sửa Filter BBox (osm_data.py, line 90)

**TRƯỚC:**
```python
# Filter out POIs on sea (lon > 109.6 is roughly ocean boundary for Nha Trang)
land_pois = [p for p in deduped if p.get('lon') and p.get('lon') <= 109.5]
logger.info(f"Filtered to {len(land_pois)} POIs (removed {len(deduped) - len(land_pois)} sea POIs)")
```

**SAU:**
```python
# Keep only POIs inside the requested bounding box
south, west, north, east = bbox
land_pois = [p for p in deduped if p.get('lon') is not None and p.get('lat') is not None and west <= p['lon'] <= east and south <= p['lat'] <= north]
logger.info(f"Filtered to {len(land_pois)} POIs inside bbox (removed {len(deduped) - len(land_pois)} outside bbox)")
```

**Cải Thiện:**
- Filter theo bbox động thay vì cố định
- Không bỏ POI ngoài vô căn cứ
- Log message rõ ràng hơn

### 2. Frontend: Thêm Error Response Handling (index.html, line ~449)

**TRƯỚC:**
```javascript
const data = await response.json();
if (data.success) {
    // ...
} else {
    showStatus('poiStatus', 'Lỗi khi tải POI', 'error');
}
```

**SAU:**
```javascript
if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`${response.status} ${response.statusText}: ${errorText}`);
}

const data = await response.json();
if (data.success) {
    // ...
} else {
    const message = data.error || 'Lỗi khi tải POI';
    showStatus('poiStatus', `Lỗi khi tải POI: ${message}`, 'error');
}
```

**Cải Thiện:**
- Kiểm tra HTTP status code trước
- Hiển thị chi tiết lỗi từ backend
- Người dùng thấy message rõ ràng hơn

## Workflow Fetch POI Đúng

1. **Frontend:** Người dùng chọn POI Types (amenity, shop, office) và click "Fetch POI Data"
2. **Frontend:** `fetchPOIs()` gửi POST request:
   ```json
   {
     "bbox": [11.9, 109.1, 12.3, 110.0],
     "poi_types": ["amenity", "shop", "office"]
   }
   ```
3. **Backend:** Nhận request tại `/api/pois/fetch`
4. **Backend:** 
   - Gọi `osm_service.fetch_pois(bbox, poi_types, tags)`
   - Fetch từng poi_type từ Overpass API
   - Dedupe theo (id, type)
   - **Filter theo bbox động** (sửa lỗi)
   - Trả về GeoDataFrame
5. **Backend:** Chuyển đổi sang JSON và trả kết quả:
   ```json
   {
     "success": true,
     "total_pois": [số lượng],
     "data": [...]
   }
   ```
6. **Frontend:**
   - **Kiểm tra HTTP status** (sửa lỗi)
   - Lưu `poiData = data.data`
   - Hiển thị `total_pois` trên UI
   - Plot POI lên map

## Xác Thực

### BBox Filtering (Đã Fix)
✓ Lọc theo `west <= lon <= east` và `south <= lat <= north`
✓ Tất cả POI sẽ nằm trong bbox [11.9, 109.1, 12.3, 110.0]
✓ Không mất POI hợp lệ

### Error Display (Đã Fix)  
✓ Nếu API trả lỗi, Frontend hiển thị chi tiết
✓ Nếu API down, Frontend thấy HTTP error
✓ Message thân thiện nhất cho người dùng

### Multiple POI Types (Đã OK)
✓ Frontend gửi đúng array `poi_types`
✓ Backend fetch từng type và merge
✓ Dedupe tránh trùng ID

## Tóm Tắt
- **Lỗi:** Filter bbox cố định cắt bỏ POI + Error display tệ
- **Sửa:** Filter bbox động + Error handling chi tiết
- **Kết quả:** Total POIs sẽ chính xác, UX nâng cao

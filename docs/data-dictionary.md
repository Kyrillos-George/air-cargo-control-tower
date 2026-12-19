# Data Dictionary

## shipments.csv — صف لكل شحنة/AWB
- awb_number: رقم بوليصة الشحن الجوي.
- booking_date: تاريخ ووقت الحجز.
- customer_id / agent_id: العميل ووكيل الشحن.
- origin / destination: كود مطار المنشأ والوجهة.
- commodity_code / commodity: نوع البضاعة.
- pieces: عدد القطع.
- gross_weight_kg: الوزن الفعلي.
- volumetric_weight_kg: الوزن الحجمي.
- chargeable_weight_kg: الوزن القابل للمحاسبة، عادة الأكبر بين الفعلي والحجمي.
- rate_per_kg_usd / revenue_usd: السعر والإيراد.
- planned_flight: الرحلة المخططة.
- cutoff_time: آخر موعد لقبول/تجهيز الشحنة.
- planned_departure / promised_delivery: الإقلاع المخطط والتسليم الموعود.
- current_status: الحالة الحالية.
- delay_hours: ساعات التأخير.
- special_handling: أكواد مناولة خاصة.
- customs_status: حالة الجمارك.

## shipment_events.csv — صف لكل حدث تتبع
- awb_number، milestone، event_time، location، source_system.

## flights.csv — صف لكل رحلة
- flight_id، flight_number، origin، destination، مواعيد مجدولة، aircraft_type، capacity_kg، booked_kg.

## customers.csv — صف لكل عميل
- customer_id، customer_name، segment، country، credit_limit_usd.

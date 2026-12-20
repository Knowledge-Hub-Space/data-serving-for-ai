import { defineDiagram } from "@docframes/diagram/validate"

/** Chương 1, mục 1.2: the end-to-end flow of a data system with AI, as three bordered blocks. */
export const dpForAiOverview = defineDiagram({
  schemaVersion: 1,
  id: "dp-for-ai-overview",
  title: "Flow tổng thể của hệ thống dữ liệu có AI",
  description: "Dữ liệu đi từ khối 1 Nguồn dữ liệu, qua khối 2 Data Platform (ingestion, storage, transform, serving), tới output của serving: BI, DS, LLM, Agent (AI consumer). Khối 3 Vận hành chạy xuyên suốt toàn bộ hệ thống.",
  layout: { mode: "grid" },
  groups: [
    { id: "khoi-1", label: "Khối 1 · Nguồn dữ liệu" },
    { id: "khoi-2", label: "Khối 2 · Data Platform" },
    { id: "khoi-3", label: "Khối 3 · Vận hành" },
    { id: "outputs", label: "Output của serving · AI consumer" },
  ],
  nodes: [
    {
      id: "src-struct", kind: "storage", label: "Database, file", sublabel: "có cấu trúc · bán cấu trúc", group: "khoi-1", pos: { col: 0, row: 0.4 },
      explanation: "Nơi phát sinh dữ liệu của doanh nghiệp: các database, file.",
    },
    {
      id: "src-unstruct", kind: "external", label: "Ảnh, âm thanh, PDF", sublabel: "phi cấu trúc", group: "khoi-1", pos: { col: 0, row: 1.6 },
      explanation: "Nơi phát sinh dữ liệu phi cấu trúc: hình ảnh, âm thanh, PDF.",
    },
    {
      id: "ingest", kind: "service", label: "Ingestion", sublabel: "thu thập đa dạng cách thức", group: "khoi-2", pos: { col: 1.25, row: 1 },
      explanation: "Thu thập dữ liệu nguồn về Data Platform bằng nhiều cách thức, gồm dữ liệu có cấu trúc, bán cấu trúc và phi cấu trúc.",
    },
    {
      id: "storage", kind: "storage", label: "Storage", sublabel: "cả 3 loại dữ liệu", group: "khoi-2", pos: { col: 2.25, row: 1 },
      explanation: "Lưu trữ dữ liệu của toàn bộ Data Platform: có cấu trúc, bán cấu trúc và phi cấu trúc.",
    },
    {
      id: "transform-sql", kind: "compute", label: "Transform SQL", sublabel: "có cấu trúc · bán cấu trúc", group: "khoi-2", pos: { col: 3.25, row: 0.4 },
      explanation: "Biến đổi dữ liệu có cấu trúc, bán cấu trúc bằng SQL.",
    },
    {
      id: "transform-ai", kind: "compute", label: "AI processor", sublabel: "framework · AI · phi cấu trúc", group: "khoi-2", emphasis: true, pos: { col: 3.25, row: 1.6 },
      explanation: "Kết hợp framework và AI để biến đổi dữ liệu phi cấu trúc thành dữ liệu có cấu trúc. Đây là vai trò AI processor.",
    },
    {
      id: "model", kind: "concept", label: "Mô hình dữ liệu", sublabel: "bảng · semantic · graph · vector", group: "khoi-2", pos: { col: 4.25, row: 1 },
      explanation: "Output của lớp transform: dữ liệu tổ chức thành một khối liên kết chặt chẽ, dưới các hình dạng bảng, semantic layer, graph, vector, kèm metadata của từng dạng.",
    },
    {
      id: "serving", kind: "service", label: "Serving", sublabel: "phục vụ từng mục đích", group: "khoi-2", pos: { col: 5.25, row: 1 },
      explanation: "Các hình dạng dữ liệu được sử dụng cho các mục đích khác nhau: BI, DS, LLM, Agent. Ở đây AI là người sử dụng dữ liệu để tạo sản phẩm AI (AI consumer).",
    },
    {
      id: "out-bi", kind: "client", label: "BI", sublabel: "dashboard · báo cáo", group: "outputs", pos: { col: 6.6, row: 0 },
      explanation: "Output của serving cho BI: dashboard, báo cáo trên mô hình dữ liệu đã tổ chức.",
    },
    {
      id: "out-ds", kind: "client", label: "Data Science", sublabel: "mining · dự đoán · khuyến nghị", group: "outputs", pos: { col: 6.6, row: 0.75 },
      explanation: "Output của serving cho DS: mining dữ liệu, dự đoán, khuyến nghị.",
    },
    {
      id: "out-llm", kind: "client", label: "LLM", sublabel: "tìm kiếm trên vector", group: "outputs", emphasis: true, pos: { col: 6.6, row: 1.5 },
      explanation: "Output của serving cho LLM: tìm kiếm trên dữ liệu vector. AI dùng dữ liệu để tạo sản phẩm AI (AI consumer).",
    },
    {
      id: "out-agent", kind: "actor", label: "Agent", sublabel: "AI agent dùng dữ liệu", group: "outputs", emphasis: true, pos: { col: 6.6, row: 2.25 },
      explanation: "Output của serving cho Agent: AI agent dùng các hình dạng dữ liệu để làm việc (AI consumer).",
    },
    {
      id: "quality", kind: "concept", label: "Quality", group: "khoi-3", pos: { col: 1.25, row: 2.9 },
      explanation: "Vận hành chất lượng dữ liệu xuyên suốt toàn bộ hệ thống.",
    },
    {
      id: "governance", kind: "concept", label: "Governance", group: "khoi-3", pos: { col: 2.58, row: 2.9 },
      explanation: "Vận hành governance xuyên suốt toàn bộ hệ thống.",
    },
    {
      id: "security", kind: "concept", label: "Security", group: "khoi-3", pos: { col: 3.92, row: 2.9 },
      explanation: "Vận hành security xuyên suốt toàn bộ hệ thống.",
    },
    {
      id: "ai-operator", kind: "actor", label: "AI operator", sublabel: "AI agent hỗ trợ vận hành", group: "khoi-3", emphasis: true, pos: { col: 5.25, row: 2.9 },
      explanation: "AI tham gia vận hành toàn bộ hệ thống dữ liệu, điển hình là các AI agent, phối hợp cùng DE.",
    },
  ],
  edges: [
    { from: "src-struct", to: "ingest", variant: "data", label: "thu thập" },
    { from: "src-unstruct", to: "ingest", variant: "data" },
    { from: "ingest", to: "storage", variant: "data" },
    { from: "storage", to: "transform-sql", variant: "data" },
    { from: "storage", to: "transform-ai", variant: "data" },
    { from: "transform-sql", to: "model", variant: "data" },
    { from: "transform-ai", to: "model", variant: "data" },
    { from: "model", to: "serving", variant: "data", label: "hình dạng dữ liệu" },
    { from: "serving", to: "out-bi", variant: "data" },
    { from: "serving", to: "out-ds", variant: "data" },
    { from: "serving", to: "out-llm", variant: "data" },
    { from: "serving", to: "out-agent", variant: "data" },
  ],
})

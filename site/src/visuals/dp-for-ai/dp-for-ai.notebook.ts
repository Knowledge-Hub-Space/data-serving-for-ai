import type { NotebookInput } from "@docframes/notebook/schema"
import { defineNotebook } from "@docframes/notebook/validate"

/**
 * Chương 1 of the course, told with frame 2. An overview: theory only, no running example.
 * Why (three ways AI uses data), what (the end-to-end flow), how (what DE and AI teams do).
 * Tools and techniques named here are background knowledge.
 */

type Chapter = NotebookInput["chapters"][number]
type Figure = Extract<Chapter["blocks"][number], { figure: unknown }>["figure"]
type At = [number, number]

// ---- figures

/** steps: the order of the chapter, why → what → how. */
/** A zone with its line split in two, since a figure's text stays on one line. */
const part = (id: string, x: number, title: string, [first, second]: [string, string]) => [
  { id, is: "zone" as const, at: [x, 40] as At, wide: 165, high: 150, title },
  { id: `${id}-t`, is: "text" as const, at: [x + 82, 108] as At, text: first },
  { id: `${id}-u`, is: "text" as const, at: [x + 82, 134] as At, text: second },
]
const order: Figure = {
  how: "steps", asks: "Chương này đi theo thứ tự nào?", claim: "background",
  picture: {
    high: 220,
    things: [...part("why", 10, "1.1 Vì sao", ["Lý do đưa AI", "vào Data Platform"]), ...part("what", 197, "1.2 Là gì", ["Data Platform và", "các điểm tích hợp AI"]), ...part("how", 384, "1.3 Làm thế nào", ["Mô hình phối hợp", "giữa DE và AI"])],
  },
  states: [
    { name: "Vì sao", says: "Ba tình huống thực tế khiến doanh nghiệp cần AI trong hệ thống dữ liệu, ứng với ba vai trò của AI.", put: { what: { faded: true }, "what-t": { faded: true }, "what-u": { faded: true }, how: { faded: true }, "how-t": { faded: true }, "how-u": { faded: true } } },
    { name: "Là gì", says: "Flow tổng thể từ nguồn qua Data Platform tới vận hành, và mỗi thành phần trong flow là gì.", put: { why: { faded: true }, "why-t": { faded: true }, "why-u": { faded: true }, how: { faded: true }, "how-t": { faded: true }, "how-u": { faded: true } } },
    { name: "Làm thế nào", says: "Trên flow đó, team DE và team AI cùng làm gì, ai chịu trách nhiệm phần nào.", put: { why: { faded: true }, "why-t": { faded: true }, "why-u": { faded: true }, what: { faded: true }, "what-t": { faded: true }, "what-u": { faded: true } } },
  ],
}

/** steps: three situations, three roles of AI. */
const hidden = { show: false }
const roles: Figure = {
  how: "steps", asks: "Doanh nghiệp cần AI ở những tình huống nào?", claim: "background",
  picture: {
    high: 290,
    things: [
      { is: "zone", at: [10, 30], wide: 170, high: 230, title: "Phi cấu trúc" },
      { is: "zone", at: [195, 30], wide: 170, high: 230, title: "Đã tổ chức" },
      { is: "zone", at: [380, 30], wide: 170, high: 230, title: "Toàn hệ thống" },
      { is: "crate", at: [70, 110], size: 0.8 },
      { is: "crate", at: [120, 110], size: 0.8 },
      { is: "table", at: [280, 110], wide: 120 },
      { is: "crate", at: [430, 110], size: 0.7, faded: true },
      { is: "table", at: [500, 110], wide: 70, faded: true },
      { id: "proc", is: "person", at: [95, 210], role: "helper" },
      { id: "proc-t", is: "text", at: [95, 240], text: "AI processor" },
      { id: "cons", is: "person", at: [280, 210] },
      { id: "cons-t", is: "text", at: [280, 240], text: "AI consumer" },
      { id: "op", is: "person", at: [465, 210], role: "chief" },
      { id: "op-t", is: "text", at: [465, 240], text: "AI operator" },
    ],
  },
  states: [
    { name: "Xử lý phi cấu trúc", real: "AI processor", says: "Doanh nghiệp sinh ra ảnh, âm thanh, PDF, văn bản tự do. SQL không đọc được, nên cần AI biến chúng thành dữ liệu có cấu trúc.", put: { cons: hidden, "cons-t": hidden, op: hidden, "op-t": hidden } },
    { name: "Tận dụng dữ liệu", real: "AI consumer", says: "Dữ liệu đã tổ chức được AI dùng để mining, tìm kiếm, khuyến nghị, dự đoán.", put: { proc: { faded: true }, "proc-t": { faded: true }, op: hidden, "op-t": hidden } },
    { name: "Vận hành hệ thống", real: "AI operator", says: "AI hỗ trợ vận hành chính hệ thống dữ liệu: review code, review hệ thống, debug pipeline, xây model mới.", put: { proc: { faded: true }, "proc-t": { faded: true }, cons: { faded: true }, "cons-t": { faded: true } } },
  ],
}

/** touch: what the DE team and the AI team do in each block. */
const NO_AI = { ai: { faded: true }, "ai-t": { faded: true } }
const cell = (id: string, title: string, col: number, row: number) => ({ id, is: "zone" as const, at: [15 + col * 135, 165 + row * 90] as At, wide: 125, high: 60, title })
const who: Figure = {
  how: "touch", asks: "Ở mỗi khối, team DE và team AI làm gì?", claim: "background",
  picture: {
    high: 330,
    things: [
      { id: "de", is: "person", at: [150, 80], role: "chief" },
      { id: "de-t", is: "text", at: [150, 105], text: "Team DE" },
      { id: "ai", is: "person", at: [410, 80] },
      { id: "ai-t", is: "text", at: [410, 105], text: "Team AI" },
      cell("src", "Nguồn", 0, 0), cell("ing", "Ingestion", 1, 0), cell("sto", "Storage", 2, 0), cell("tra", "Transform", 3, 0),
      cell("srv", "Serving", 0, 1), cell("ops", "Vận hành", 1, 1), cell("infra", "Hạ tầng, CI/CD", 2, 1),
    ],
  },
  states: [
    { on: "src", name: "Nguồn", says: "DE làm trực tiếp với nguồn dữ liệu, xây luồng lấy dữ liệu ra khỏi nguồn.", put: NO_AI },
    { on: "ing", name: "Ingestion", says: "DE xây luồng thu thập dữ liệu có cấu trúc, bán cấu trúc và phi cấu trúc về Data Platform.", put: NO_AI },
    { on: "sto", name: "Storage", says: "DE tổ chức lưu trữ cho toàn bộ dữ liệu của Data Platform.", put: NO_AI },
    { on: "tra", name: "Transform", says: "DE transform dữ liệu có cấu trúc, bán cấu trúc, modeling dữ liệu business, chọn Data Warehouse Design Pattern, tổ chức Semantic Layer. AI processor transform dữ liệu phi cấu trúc thành có cấu trúc." },
    { on: "srv", name: "Serving", says: "DE hosting, deploy BI tool, Vector Database, Graph Database, môi trường cho AI, LLM phát triển và chạy. AI consumer serving dữ liệu dựa trên mô hình DE đã tổ chức." },
    { on: "ops", name: "Vận hành", says: "DE vận hành toàn bộ hệ thống: quality, governance, security. AI operator phối hợp chặt với DE xây luồng vận hành với sự giúp sức của AI Agent." },
    { on: "infra", name: "Hạ tầng, CI/CD", says: "DE chuẩn bị công cụ, hạ tầng, luồng CI/CD để production hoá toàn bộ quy trình xây Data Platform.", put: NO_AI },
  ],
}

export const dpForAiNotebook = defineNotebook({
  schemaVersion: 1,
  kind: "notebook",
  id: "dp-for-ai",
  title: "Dữ liệu cho AI",
  cover: { question: "Trong một hệ thống dữ liệu có AI, DE và AI đứng ở đâu, làm gì?", object: "crate", color: "blue" },
  hero: { mark: "1", name: "chương 1", ticket: { tag: "Chương 1", value: "Dữ liệu cho AI" } },
  chapters: [
    {
      id: "intro", part: "intro", title: "Chương 1 · Giới thiệu", asks: "Chương này để làm gì?", minutes: 2,
      summary: "Chương tổng quan về một hệ thống dữ liệu có AI: flow tổng thể từ đầu đến cuối, và vai trò của DE và AI trong hệ thống đó.",
      blocks: [
        { lead: "Chương này là phần tổng quan, chỉ mô tả lý thuyết. Nó đi theo ba câu hỏi: vì sao, là gì, làm thế nào. Bấm từng bước để xem thứ tự." },
        { figure: order },
        { h: "Chương này có hai vai trò" },
        { list: ["Làm rõ vai trò của DE và AI trong một hệ thống dữ liệu.", "Đưa ra flow hoạt động tổng quan của dữ liệu từ đầu đến cuối, từ đó mapping được từng vai trò vào flow."], ordered: true },
        { h: "Đọc xong trả lời được" },
        { answers: ["Trong một hệ thống vận hành sử dụng dữ liệu, dữ liệu đi qua những lớp nào, ra những hình dạng nào?", "Vai trò của DE và AI trong hệ thống là gì?"] },
        // Required by Docframes; hidden by globals.css (no trust labels in this site).
        { claims: true },
        // Required by Docframes; hidden by globals.css (the pager already leads to 1.1).
        { ways: [{ title: "Đọc từ đầu", text: "Đi lần lượt 1.1, 1.2, 1.3.", to: "why" }, { title: "Chỉ có 10 phút", text: "Xem flow tổng thể ở 1.2, rồi vai trò ở 1.3.", to: "what" }] },
      ],
      close: "Vì sao có hệ thống này, nó là gì, và ai làm gì trong đó.",
    },
    {
      id: "why", part: "overview", title: "1.1 Vì sao", asks: "Vì sao hệ thống dữ liệu cần AI?", minutes: 5,
      summary: "Ba tình huống thực tế trong doanh nghiệp: xử lý dữ liệu phi cấu trúc, tận dụng dữ liệu đã tổ chức, vận hành hệ thống dữ liệu. Mỗi tình huống ứng với một cách AI dùng dữ liệu.",
      blocks: [
        { lead: "AI có mặt trong hệ thống dữ liệu vì ba tình huống thực tế. Mỗi tình huống ứng với một vai trò của AI. Bấm từng bước." },
        { figure: roles },
        { h: "Tình huống 1 · Dữ liệu phi cấu trúc phát sinh: AI processor" },
        "Doanh nghiệp liên tục sinh ra dữ liệu không có cấu trúc. Để dùng được, cần áp dụng thư viện hoặc thuật toán AI để biến chúng thành dữ liệu có cấu trúc.",
        { table: { columns: ["Kỹ thuật AI", "Ví dụ thư viện, công cụ"], rows: [
          ["Ảnh, scan, PDF", "OCR, phân tích bố cục tài liệu, computer vision", "Tesseract, PaddleOCR"],
          ["Âm thanh, ghi âm cuộc gọi", "Speech-to-text, tách người nói", "Whisper, các dịch vụ speech-to-text"],
          ["Văn bản tự do: email, chat, review", "NLP, LLM trích thực thể, phân loại, sentiment", "spaCy, Hugging Face Transformers, LLM"],
          ["Video", "Tách khung hình kết hợp computer vision và speech-to-text", "OpenCV kết hợp các công cụ trên"],
          ["Mọi loại trên, để tìm theo ý nghĩa", "Embedding", "sentence-transformers, các model embedding"],
        ], claims: ["background", "background"] } },
        { h: "Tình huống 2 · Tận dụng dữ liệu doanh nghiệp: AI consumer" },
        { list: ["Mining dữ liệu: tìm hidden pattern, hành vi người dùng.", "Tìm kiếm thông tin khách hàng: LLM search trên vector.", "Feature store, hệ khuyến nghị.", "Dự đoán thông tin tương lai."] },
        "Ở đây AI tiêu thụ dữ liệu đã được tổ chức sẵn.",
        { h: "Tình huống 3 · Vận hành hệ thống dữ liệu: AI operator" },
        { list: ["Hỗ trợ review code, review hệ thống.", "Debug lỗi pipeline.", "Xây dựng các model mới."] },
        "Điển hình là xây dựng các hệ thống agentic để vận hành toàn bộ hệ thống dữ liệu doanh nghiệp.",
      ],
      close: "Ba tình huống, ba vai trò: AI processor, AI consumer, AI operator.",
    },
    {
      id: "what", part: "architecture", title: "1.2 Là gì", asks: "Hệ thống dữ liệu có AI là gì, gồm những gì?", minutes: 6, before: "why",
      summary: "Flow tổng thể gồm ba khối: nguồn dữ liệu, Data Platform với ingestion, storage, transform, serving, và vận hành xuyên suốt. Xem từng thành phần là gì, rồi mapping với ba tình huống ở 1.1.",
      blocks: [
        { diagram: "dp-for-ai-overview" },
        { lead: "Hệ thống dữ liệu của doanh nghiệp gồm ba khối. Khối 1 sinh ra dữ liệu, khối 2 tập trung và tổ chức dữ liệu, khối 3 vận hành toàn bộ." },
        { h: "Flow tổng thể" },
        "Dữ liệu đi theo một chiều: từ khối 1 Nguồn dữ liệu, vào khối 2 Data Platform qua ingestion, storage, transform, serving, rồi tới các output BI, DS, LLM, Agent. Khối 3 Vận hành chạy xuyên suốt toàn bộ hệ thống.",
        "**Data Platform** là hệ thống centralize dữ liệu từ tất cả các nguồn về một nơi.",
        { h: "Từng thành phần là gì" },
        { list: [
          "**Khối 1 · Nguồn dữ liệu**: nơi phát sinh dữ liệu của doanh nghiệp. Database, file là dữ liệu có cấu trúc, bán cấu trúc. Hình ảnh, âm thanh, PDF là dữ liệu phi cấu trúc.",
          "**Ingestion**: thu thập dữ liệu nguồn về Data Platform bằng nhiều cách thức, cho cả dữ liệu có cấu trúc, bán cấu trúc và phi cấu trúc.",
          "**Storage**: lưu trữ dữ liệu của toàn bộ Data Platform, cả ba loại dữ liệu.",
          "**Transform**: biến đổi, modeling, cấu trúc dữ liệu thành một khối liên kết chặt chẽ. Có hai nhánh: SQL cho dữ liệu có cấu trúc, bán cấu trúc; framework kết hợp AI cho dữ liệu phi cấu trúc, đây là vai trò **AI processor**.",
          "**Mô hình dữ liệu**: output của transform, dưới bốn hình dạng bảng, semantic layer, graph, vector, kèm metadata của từng dạng.",
          "**Serving**: sử dụng các hình dạng dữ liệu cho từng mục đích. Output là BI, Data Science, LLM, Agent. Ở đây AI dùng dữ liệu để tạo sản phẩm AI, đây là vai trò **AI consumer**.",
          "**Khối 3 · Vận hành**: quality, governance, security xuyên suốt toàn bộ hệ thống. AI agent phối hợp cùng DE để vận hành, đây là vai trò **AI operator**.",
        ] },
        { h: "Mapping với ba tình huống ở 1.1" },
        { table: { columns: ["Vai trò của AI", "Nằm ở đâu trong flow"], rows: [
          ["Dữ liệu phi cấu trúc phát sinh", "AI processor", "Khối 2 · Transform, nhánh dữ liệu phi cấu trúc"],
          ["Tận dụng dữ liệu doanh nghiệp", "AI consumer", "Khối 2 · Serving"],
          ["Vận hành hệ thống dữ liệu", "AI operator", "Khối 3 · Vận hành, xuyên suốt mọi khối"],
        ], claims: ["background", "background"] } },
      ],
      close: "Ba khối, một flow. Mỗi vai trò của AI có một chỗ đứng rõ ràng trong flow.",
    },
    {
      id: "how", part: "deeper", title: "1.3 Làm thế nào", asks: "Team DE và team AI cùng làm thế nào?", minutes: 5, before: "what",
      summary: "Trên flow ở 1.2, bóc tách việc của team DE và team AI ở từng khối. Mục tiêu là rõ trách nhiệm, biết việc làm, để cùng trả lời được câu hỏi vì sao và là gì.",
      blocks: [
        { lead: "Đây không phải từng người làm chi tiết ra sao, mà là hai team cùng làm gì trên flow. Chạm vào từng khối." },
        { figure: who },
        { h: "Team DE" },
        { list: ["Xây dựng luồng, làm trực tiếp ở khối 1 nguồn dữ liệu và khối 2 Data Platform: ingestion, lưu trữ, transform dữ liệu có cấu trúc, bán cấu trúc.", "Chuẩn bị công cụ, hạ tầng, luồng CI/CD để production hoá toàn bộ quy trình xây Data Platform.", "Modeling dữ liệu business, đề xuất cách chọn Data Warehouse Design Pattern.", "Hosting, deploy các công cụ phục vụ serving: BI tool, Vector Database, Graph Database; tổ chức Semantic Layer; môi trường cho AI, LLM phát triển và chạy.", "Vận hành toàn bộ hệ thống: quality, governance, security."] },
        { h: "Team AI" },
        { list: ["**AI processor**: tham gia transform dữ liệu phi cấu trúc thành dữ liệu có cấu trúc để sử dụng.", "**AI consumer**: serving dữ liệu dựa trên các định dạng, mô hình dữ liệu mà DE đã tổ chức trước đó.", "**AI operator**: phối hợp chặt chẽ với DE để xây luồng vận hành toàn bộ hệ thống dữ liệu với sự giúp sức của AI Agent."] },
        { h: "Hai team cùng làm" },
        { table: { columns: ["Team DE", "Team AI"], rows: [
          ["Nguồn, Ingestion, Storage", "Xây luồng thu thập và lưu trữ", "Không tham gia trực tiếp"],
          ["Transform", "Dữ liệu có cấu trúc, bán cấu trúc; modeling", "AI processor: dữ liệu phi cấu trúc"],
          ["Serving", "Hạ tầng, công cụ, mô hình dữ liệu", "AI consumer: sản phẩm AI trên mô hình đó"],
          ["Vận hành", "Quality, governance, security", "AI operator: AI Agent hỗ trợ vận hành"],
        ], claims: ["background", "background"] } },
        "DE dựng hệ thống ở 1.2. AI dùng hệ thống đó theo ba vai trò ở 1.1. Ranh giới trách nhiệm nằm ở chỗ hai team gặp nhau: Transform, Serving và Vận hành.",
      ],
      close: "DE xây và vận hành hệ thống dữ liệu. AI xử lý, sử dụng và cùng vận hành nó.",
    },
  ],
})

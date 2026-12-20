# Lệnh thường dùng của repo. Chạy `make help` để xem danh sách.
PORT      ?= 4310
SITE_BASE ?=

DOCFRAMES     := ../docframes
DOCFRAMES_URL := https://github.com/luuduccanh34/docframes.git

.DEFAULT_GOAL := help
.PHONY: help setup web site-check site-build

help: ## Liệt kê các lệnh
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-11s %s\n", $$1, $$2}'

setup: ## Cài site, chỉ cần một lần (Node 22+; tự clone docframes vào cạnh repo này nếu chưa có)
	@command -v node >/dev/null || { echo "Thiếu Node. Cài bản 22 trở lên tại https://nodejs.org rồi chạy lại make setup."; exit 1; }
	@node -e 'if (+process.versions.node.split(".")[0] < 22) { console.error("Cần Node 22 trở lên, máy đang có " + process.version + "."); process.exit(1) }'
	@command -v corepack >/dev/null || { echo "Thiếu corepack. Chạy: npm install -g corepack"; exit 1; }
	@test -d $(DOCFRAMES) || git clone --depth 1 $(DOCFRAMES_URL) $(DOCFRAMES)
	@cd $(DOCFRAMES) && corepack pnpm install --frozen-lockfile
	@cd site && corepack pnpm install --frozen-lockfile
	@echo "Xong. Chạy: make web"

web: ## Mở site tại http://localhost:4310/
	@test -d site/node_modules || $(MAKE) setup
	@cd site && corepack pnpm exec next dev --port $(PORT)

site-check: ## Kiểm tra site: sơ đồ, flow, sổ, link và kiểu TypeScript
	@cd site && corepack pnpm run check --strict && corepack pnpm typecheck

site-build: ## Xuất site thành trang tĩnh ở site/out; tắt make web trước. SITE_BASE=/data-serving-for-ai khi đặt ở địa chỉ con
	@cd site && SITE_EXPORT=1 SITE_BASE=$(SITE_BASE) corepack pnpm build
